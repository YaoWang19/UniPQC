#!/usr/bin/env python3
"""Recompute ML-DSA signing latency distributions (Table 7) at the C_FF boundary
from data/r1/sign_model.csv and data/sign_stats/sign_samples.csv (30,000 signatures).
"""
import csv
import statistics as st
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
F_MHZ = 294.1


def pct(xs, p):
    xs = sorted(xs)
    k = (len(xs) - 1) * p / 100.0
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def compute() -> list[dict]:
    model = {
        r["param_set"]: {k: (float(v) if k != "param_set" else v) for k, v in r.items()}
        for r in csv.DictReader((REPO / "data/r1/sign_model.csv").open(encoding="utf-8"))
    }
    samples = list(csv.DictReader((REPO / "data/sign_stats/sign_samples.csv").open(encoding="utf-8")))
    out = []
    for ps, m in sorted(model.items()):
        full = m["acc_head"] + m["acc_tail"] + m["final"]
        cyc = []
        for s in samples:
            if s["param_set"] != ps:
                continue
            c = m["setup"] + m["drain"]
            for o in s["outcomes"].split():
                c += m["rejected"] if o in ("z_r0", "ct0") else full
            cyc.append(c)
        us = [c / F_MHZ for c in cyc]
        first = (m["setup"] + full + m["drain"]) / F_MHZ
        out.append(dict(
            param_set=ps,
            signatures=len(us),
            first_attempt_us=round(first, 1),
            mean_us=round(st.mean(us), 1),
            median_us=round(pct(us, 50), 1),
            p95_us=round(pct(us, 95), 1),
            p99_us=round(pct(us, 99), 1),
            max_us=round(max(us), 1),
            mean_over_first=round(st.mean(us) / first, 2),
            setup_us=round(m["setup"] / F_MHZ, 1),
            rejected_attempt_us=round(m["rejected"] / F_MHZ, 1),
            accepted_attempt_us=round(full / F_MHZ, 1),
            model_max_err_pct=round(m["max_abs_err_pct"], 2),
            rtl_runs=int(m["runs"]),
        ))
    return out


def main() -> int:
    rows = compute()
    ref = list(csv.DictReader((REPO / "data/r1/sign_latency_stats.csv").open(encoding="utf-8")))
    assert len(rows) == len(ref)
    for got, r in zip(rows, ref):
        for k, v in got.items():
            assert str(v) == r[k], f"Mismatch in {got['param_set']}.{k}: got {v}, ref {r[k]}"
        print(f"  {got['param_set']}: mean={got['mean_us']} us, median={got['median_us']} us, "
              f"P95={got['p95_us']} us, P99={got['p99_us']} us, first={got['first_attempt_us']} us")
    print("Signing latency stats OK: 3/3 parameter sets match data/r1/sign_latency_stats.csv exactly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
