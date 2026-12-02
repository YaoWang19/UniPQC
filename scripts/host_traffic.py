#!/usr/bin/env python3
"""Recompute per-operation host transfer counts and W32/P24 byte volumes (Table 12)
from data/measurement_audit/all18.csv and microprograms/<fixture>/.
"""
import csv
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

FIX = {
    ("ml_kem_512", "keygen"): "mlkem_kg_512", ("ml_kem_512", "encaps"): "dataflow_512",
    ("ml_kem_512", "decaps"): "decaps_512", ("ml_kem_768", "keygen"): "mlkem_kg_768",
    ("ml_kem_768", "encaps"): "dataflow_768", ("ml_kem_768", "decaps"): "decaps_768",
    ("ml_kem_1024", "keygen"): "mlkem_kg_1024", ("ml_kem_1024", "encaps"): "dataflow_1024",
    ("ml_kem_1024", "decaps"): "decaps_1024",
    ("ml_dsa_44", "keygen"): "mldsa_kg_44", ("ml_dsa_44", "sign"): "mldsa_sign_44",
    ("ml_dsa_44", "verify"): "mldsa_verify_44", ("ml_dsa_65", "keygen"): "mldsa_kg_65",
    ("ml_dsa_65", "sign"): "mldsa_sign_65", ("ml_dsa_65", "verify"): "mldsa_verify_65",
    ("ml_dsa_87", "keygen"): "mldsa_kg_87", ("ml_dsa_87", "sign"): "mldsa_sign_87",
    ("ml_dsa_87", "verify"): "mldsa_verify_87",
}


def noncomment_lines(p: Path) -> list[str]:
    return [l.strip() for l in p.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("//")]


def main() -> int:
    all18 = list(csv.DictReader((REPO / "data/measurement_audit/all18.csv").open(encoding="utf-8")))
    ref = list(csv.DictReader((REPO / "data/host_traffic/host_traffic.csv").open(encoding="utf-8")))
    assert len(all18) == len(ref) == 18

    for r, ref_row in zip(all18, ref):
        fx = REPO / "microprograms" / FIX[(r["param_set"], r["flow"])]
        kinds = [int(x, 16) for x in noncomment_lines(fx / "dma_kind.hex")]
        slen = [int(x, 16) for x in noncomment_lines(fx / "shake_len.hex")]
        nprog = len(noncomment_lines(fx / "prog.hex"))
        b = {k: int(r[k]) for k in ("bank_load_beats", "bank_store_beats", "aux_in_beats", "aux_out_beats", "shake_abs_beats")}
        in_coef = b["bank_load_beats"] + b["aux_in_beats"]
        out_coef = b["bank_store_beats"] + b["aux_out_beats"]
        shake_b = 8 * b["shake_abs_beats"]

        assert int(ref_row["C_FF"]) == int(r["total_cycles"])
        assert int(ref_row["xfer_list_entries"]) == len(kinds)
        assert int(ref_row["shake_episodes"]) == len(slen)
        assert int(ref_row["ps2pl_bytes_W32"]) == 4 * in_coef + shake_b
        assert int(ref_row["pl2ps_bytes_W32"]) == 4 * out_coef
        assert int(ref_row["ps2pl_bytes_P24"]) == 3 * in_coef + shake_b
        assert int(ref_row["pl2ps_bytes_P24"]) == 3 * out_coef
        assert int(ref_row["program_words"]) == nprog
        assert int(ref_row["program_bytes"]) == 4 * nprog
    print("Host traffic verification OK: 18/18 flows match data/host_traffic/host_traffic.csv exactly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
