#!/usr/bin/env python3
"""Recompute per-operation area-time (AT), summed ATP, UltraRAM288 capacity
sensitivity, and eight-point ENS weight sensitivity (Tables 9, 10, and 11).

KaLi reference: IEEE TCAS-I 70(2), 2023, Table I & Table II (p. 755).
ENS proxy (Eq. 7): LUT/4 + FF/8 + w_B * BRAM36 + w_D * DSP (Guo & Li, TCAS-I 2023;
LightHD, IEEE TC 2026).
"""
import csv
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
F_MHZ = 294.1
U = dict(lut=29219, ff=12974, bram36=16, dsp=35)
U_URAM = dict(lut=29219, ff=12974, bram36=24, dsp=35)  # +1 URAM288 = +8 BRAM36 equiv
K = dict(lut=23347, ff=9798, bram36=24, dsp=4)


def ens(d, wb=200, wd=100):
    return d["lut"] / 4 + d["ff"] / 8 + wb * d["bram36"] + wd * d["dsp"]


def main() -> int:
    sign = {r["param_set"]: r for r in csv.DictReader((REPO / "data/r1/sign_latency_stats.csv").open(encoding="utf-8"))}
    t_u = {
        ("ML-KEM-1024", "KeyGen"): 42696 / F_MHZ,
        ("ML-KEM-1024", "Encaps"): 53523 / F_MHZ,
        ("ML-KEM-1024", "Decaps"): 65944 / F_MHZ,
        ("ML-DSA-65", "KeyGen"): 81607 / F_MHZ,
        ("ML-DSA-65", "Verify"): 84317 / F_MHZ,
        ("ML-DSA-65", "Sign (first attempt)"): 129540 / F_MHZ,
        ("ML-DSA-65", "Sign (mean)"): float(sign["ml_dsa_65"]["mean_us"]),
    }
    t_k = {
        ("ML-KEM-1024", "KeyGen"): 33.7,
        ("ML-KEM-1024", "Encaps"): 42.04,
        ("ML-KEM-1024", "Decaps"): 51.5,
        ("ML-DSA-65", "KeyGen"): 87.48,
        ("ML-DSA-65", "Verify"): 96.76,
        ("ML-DSA-65", "Sign (first attempt)"): 180.54,
        ("ML-DSA-65", "Sign (mean)"): 180.54,
    }
    eu, eu_u, ek = ens(U), ens(U_URAM), ens(K)
    sums = {
        "ML-KEM-1024 sum": [("ML-KEM-1024", o) for o in ("KeyGen", "Encaps", "Decaps")],
        "ML-DSA-65 sum, first-attempt Sign": [("ML-DSA-65", o) for o in ("KeyGen", "Sign (first attempt)", "Verify")],
        "ML-DSA-65 sum, mean Sign": [("ML-DSA-65", o) for o in ("KeyGen", "Sign (mean)", "Verify")],
    }

    # Verify atp_recalc.csv
    ref_atp = list(csv.DictReader((REPO / "data/r1/atp_recalc.csv").open(encoding="utf-8")))
    got_atp = []
    for key in t_u:
        got_atp.append(dict(
            scheme=key[0], operation=key[1],
            unipqc_us=round(t_u[key], 1), kali_us=t_k[key],
            unipqc_AT=round(eu * t_u[key] / 1e6, 3),
            kali_AT=round(ek * t_k[key] / 1e6, 3),
            ratio=round(eu * t_u[key] / (ek * t_k[key]), 2),
        ))
    for name, ops in sums.items():
        tu, tk = sum(t_u[o] for o in ops), sum(t_k[o] for o in ops)
        got_atp.append(dict(
            scheme=name, operation="sum",
            unipqc_us=round(tu, 1), kali_us=round(tk, 2),
            unipqc_AT=round(eu * tu / 1e6, 2),
            kali_AT=round(ek * tk / 1e6, 2),
            ratio=round(eu * tu / (ek * tk), 2),
        ))
    assert len(got_atp) == len(ref_atp)
    for g, r in zip(got_atp, ref_atp):
        for k, v in g.items():
            assert str(v) == r[k], f"ATP mismatch {g['scheme']}/{k}: got {v}, ref {r[k]}"

    # Verify atp_sensitivity.csv & print Table 11 (excl. and incl. URAM)
    ref_sens = list(csv.DictReader((REPO / "data/r1/atp_sensitivity.csv").open(encoding="utf-8")))
    weights = [(200, 100), (100, 100), (200, 200), (200, 50), (100, 200), (400, 100), (400, 50), (0, 0)]
    print(f"ENS: UniPQC={eu:.1f} (incl. URAM={eu_u:.1f}), KaLi={ek:.1f}")
    print("Table 11 ratios (ML-KEM-1024 excl/incl | ML-DSA-65 1st-attempt excl/incl):")
    for (wb, wd), r in zip(weights, ref_sens):
        assert int(r["bram_weight"]) == wb and int(r["dsp_weight"]) == wd
        kem_ex = round(ens(U, wb, wd) * sum(t_u[o] for o in sums["ML-KEM-1024 sum"]) / (ens(K, wb, wd) * sum(t_k[o] for o in sums["ML-KEM-1024 sum"])), 2)
        kem_in = round(ens(U_URAM, wb, wd) * sum(t_u[o] for o in sums["ML-KEM-1024 sum"]) / (ens(K, wb, wd) * sum(t_k[o] for o in sums["ML-KEM-1024 sum"])), 2)
        dsa_ex = round(ens(U, wb, wd) * sum(t_u[o] for o in sums["ML-DSA-65 sum, first-attempt Sign"]) / (ens(K, wb, wd) * sum(t_k[o] for o in sums["ML-DSA-65 sum, first-attempt Sign"])), 2)
        dsa_in = round(ens(U_URAM, wb, wd) * sum(t_u[o] for o in sums["ML-DSA-65 sum, first-attempt Sign"]) / (ens(K, wb, wd) * sum(t_k[o] for o in sums["ML-DSA-65 sum, first-attempt Sign"])), 2)
        assert float(r["ML-KEM-1024 sum"]) == kem_ex
        assert float(r["ML-DSA-65 sum, first-attempt Sign"]) == dsa_ex
        print(f"  wB={wb:3d}, wD={wd:3d} -> KEM {kem_ex:.2f}x / {kem_in:.2f}x | DSA {dsa_ex:.2f}x / {dsa_in:.2f}x")
    print("ATP and sensitivity verification OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
