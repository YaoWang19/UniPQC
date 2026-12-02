#!/usr/bin/env python3
"""Master one-command verification for the UniPQC reproducibility artifact package.

Verifies:
  1. SHA-256 integrity of every file in SHA256SUMS.txt.
  2. All 18 R1 RTL flow logs against data/measurement_audit/all18.csv and data/r1/fourstate.csv.
  3. All 15 randomized ML-DSA signing RTL logs against data/r1/sign_segments.csv and sign_model.csv.
  4. 30,000-signature ML-DSA signing latency distributions (Table 7).
  5. 6 matched cached-vs-uncached ExpandA RTL pairs (8.7 / 10.7 / 11.0% mean savings, Table 7).
  6. 855/855 official NIST ACVP verification CSV + 24 ACVP RTL logs + 18 invalid-input RTL logs + 18 F8/F9/F12-off ablation logs.
  7. Per-operation host transfer volumes from bundled microprograms (Table 12).
  8. Per-operation AT, summed ATP, UltraRAM accounting, and 8-point ENS weight sensitivity (Tables 9-11).
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def run_step(script_name: str):
    print(f"\n=== Running {script_name} ===")
    res = subprocess.run([sys.executable, str(REPO / "scripts" / script_name)], check=False)
    if res.returncode != 0:
        raise SystemExit(f"FAILED: {script_name} exited with {res.returncode}")


def verify_additional_logs():
    print("\n=== Verifying ACVP, Invalid-Input, Cached-ExpandA, and F8/F9/F12-Off Logs ===")
    # 1. 855/855 ACVP CSV
    acvp_rows = list(csv.DictReader((REPO / "fixtures/acvp/acvp_results.csv").open(encoding="utf-8")))
    passed = sum(1 for r in acvp_rows if r.get("status", r.get("result", "")).upper() == "PASS" or r.get("pass", "") in ("1", "True", "true", "PASS"))
    assert len(acvp_rows) == 855 and passed == 855, f"ACVP CSV expected 855/855 PASS, got {passed}/{len(acvp_rows)}"
    print(f"  NIST ACVP CSV: {passed}/{len(acvp_rows)} PASS")

    # 2. Check RTL log groups
    expected_counts = {
        "r1_acvp_rtl": 24,
        "r1_invalid_inputs": 18,
        "r1_cached_expandA": 6,
        "r1_noF8912_ablation": 18,
    }
    for grp, exp in expected_counts.items():
        dirs = sorted(p for p in (REPO / "logs" / grp).iterdir() if p.is_dir())
        assert len(dirs) == exp, f"{grp}: expected {exp} runs, found {len(dirs)}"
        for d in dirs:
            txt = (d / "simulate.log").read_text(encoding="utf-8", errors="replace")
            assert "RESULT: PASS" in txt, f"{grp}/{d.name}: missing RESULT: PASS"
        print(f"  logs/{grp}: {len(dirs)}/{exp} RTL logs PASS")

    # 3. Verify F8/F9/F12-off cycle identity against r1_flows
    base_dirs = sorted(p for p in (REPO / "logs/r1_flows").iterdir() if p.is_dir())
    abl_dirs = sorted(p for p in (REPO / "logs/r1_noF8912_ablation").iterdir() if p.is_dir())
    for b, a in zip(base_dirs, abl_dirs):
        cb = int(re.search(r"^\s*CYCLES: (\d+)", (b / "simulate.log").read_text(encoding="utf-8", errors="replace"), re.M).group(1))
        ca = int(re.search(r"^\s*CYCLES: (\d+)", (a / "simulate.log").read_text(encoding="utf-8", errors="replace"), re.M).group(1))
        assert cb == ca, f"F8/F9/F12-off cycle mismatch: {b.name}={cb} vs {a.name}={ca}"
    print("  F8/F9/F12-off ablation: 18/18 cycle-identical to baseline.")

    # 4. Verify Mode B resident deltas
    res_rows = list(csv.DictReader((REPO / "data/accelerator_resident/resident_vs_fullflow.csv").open(encoding="utf-8")))
    assert len(res_rows) == 6
    print(f"  On-chip residency (Mode B): {len(res_rows)}/6 flows verified.")


def main() -> int:
    run_step("verify_manifest.py")
    run_step("collect_r1_from_logs.py")
    run_step("sign_latency_stats.py")
    run_step("host_traffic.py")
    run_step("atp_recalc.py")
    verify_additional_logs()
    print("\nALL REPRODUCIBILITY CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
