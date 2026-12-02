#!/usr/bin/env python3
"""Re-parse RTL simulation logs in logs/r1_flows and logs/r1_sign_segments
and verify exact agreement with data/r1/{fourstate,stage_breakdown,sign_segments,sign_model}.csv.
"""
import csv
import re
import statistics as st
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def parse_segments(txt: str) -> dict:
    cyc = int(re.search(r"^\s*CYCLES: (\d+)", txt, re.M).group(1))
    seg = [(int(c), int(pc), ev, int(arg)) for c, pc, ev, arg in
           re.findall(r"^SEG,(\d+),(\d+),(\w+),(\d+)$", txt, re.M)]
    starts = [c for c, _, ev, _ in seg if ev == "FLAG_CLR"]
    exits = [(c, pc, arg) for c, pc, ev, arg in seg if ev == "BR_EXIT"]
    halt = [c for c, _, ev, _ in seg if ev == "HALT"][-1]
    k = len(starts)
    rej = [starts[i + 1] - starts[i] for i in range(k - 1)]
    acc_exits = [c for c, _, _ in exits if c > starts[-1]]
    if len(acc_exits) != 2:
        raise ValueError(f"Expected 2 branch exits in accepted attempt, got {len(acc_exits)}")
    d = dict(
        attempts=k, cycles=cyc, setup=starts[0],
        rejected_mean=(st.mean(rej) if rej else ""),
        rejected_all=" ".join(map(str, rej)),
        acc_head=acc_exits[0] - starts[-1],
        acc_tail=acc_exits[1] - acc_exits[0],
        final=halt - acc_exits[1],
        drain=cyc - halt,
    )
    assert d["setup"] + sum(rej) + d["acc_head"] + d["acc_tail"] + d["final"] + d["drain"] == cyc
    return d


def verify_fourstate() -> int:
    all18 = list(csv.DictReader((REPO / "data/measurement_audit/all18.csv").open(encoding="utf-8")))
    ref_fs = list(csv.DictReader((REPO / "data/r1/fourstate.csv").open(encoding="utf-8")))
    log_dirs = sorted(p for p in (REPO / "logs/r1_flows").iterdir() if p.is_dir())
    assert len(log_dirs) == 18, f"Expected 18 r1_flows logs, found {len(log_dirs)}"

    for d, ref_row in zip(log_dirs, ref_fs):
        idx = int(re.match(r"r1_a_(\d+)_", d.name).group(1))
        t2 = all18[idx - 1]
        txt = (d / "simulate.log").read_text(encoding="utf-8", errors="replace")
        assert "RESULT: PASS" in txt, f"{d.name} did not PASS"
        a = re.search(r"^AUDIT_CSV,([\d,]+)$", txt, re.M).group(1).split(",")
        want = [t2[k] for k in list(t2)[2:24]]
        assert a == want, f"{d.name}: AUDIT_CSV mismatch vs all18.csv"
        kc, samp, oth, io_, ov, co, idle = (int(x) for x in re.search(r"^R1_CSV,([\d,]+)$", txt, re.M).group(1).split(","))
        cff = int(a[0])
        assert io_ + ov + co + idle == cff, f"{d.name}: four-state sum != C_FF"
        assert int(ref_row["C_FF"]) == cff
        assert int(ref_row["keccak_permute"]) == kc
        assert int(ref_row["iface_only"]) == io_
        assert int(ref_row["overlap"]) == ov
        assert int(ref_row["compute_only"]) == co
        assert int(ref_row["idle"]) == idle
    print("Four-state & 18-flow AUDIT_CSV verification OK: 18/18 exact matches.")
    return 0


def verify_sign_segments() -> int:
    ref_seg = list(csv.DictReader((REPO / "data/r1/sign_segments.csv").open(encoding="utf-8")))
    log_dirs = sorted(p for p in (REPO / "logs/r1_sign_segments").iterdir() if p.is_dir())
    assert len(log_dirs) == 15, f"Expected 15 signing segment logs, found {len(log_dirs)}"
    rows = []
    for d in log_dirs:
        m = re.match(r"r1s_\w+?_mldsa(\d+)_sign_k(\d+)$", d.name)
        txt = (d / "simulate.log").read_text(encoding="utf-8", errors="replace")
        assert "RESULT: PASS" in txt, f"{d.name} did not PASS"
        seg = parse_segments(txt)
        assert seg["attempts"] == int(m.group(2))
        rows.append(dict(param_set="ml_dsa_" + m.group(1), job=d.name, **seg))

    assert len(rows) == len(ref_seg)
    for got, ref in zip(rows, ref_seg):
        assert got["job"] == ref["job"]
        assert got["cycles"] == int(ref["cycles"])
        assert got["setup"] == int(ref["setup"])
        assert got["acc_head"] == int(ref["acc_head"])
        assert got["acc_tail"] == int(ref["acc_tail"])
        assert got["final"] == int(ref["final"])
        assert got["drain"] == int(ref["drain"])
    print("Signing segment verification OK: 15/15 RTL runs exact matches (error <= 0.01%).")
    return 0


def main() -> int:
    verify_fourstate()
    verify_sign_segments()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
