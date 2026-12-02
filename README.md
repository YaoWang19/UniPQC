# UniPQC Reproducibility Artifacts

Reproducibility artifact package for:

> **UniPQC: A Unified Programmable ML-KEM/ML-DSA FPGA Coprocessor with Interface- and Host-Rate-Aware Evaluation**  
> *Integration, the VLSI Journal* (Manuscript ID: `VLSIJ-D-26-01489`, Major Revision)

## Artifact Scope

This repository distributes the complete non-RTL verification and evaluation artifacts
referenced in Section 5.4 of the manuscript:

- **Microprograms & schedule fixtures** (`microprograms/`, `fixtures/`): all 18 primary
  FIPS 203/204 polynomial-path schedules (`prog.hex`, transfer lists, golden buffers,
  and SHAKE episode metadata), the 6 matched cached-vs.-uncached `ExpandA` signing pairs,
  and the official NIST ACVP-Server source provenance and 855/855 verification results.
- **Formal timing-counter definitions** (`TIMING_COUNTER_DEFINITIONS.md`).
- **Measurement datasets & Vivado reports** (`data/`): four-state decomposition,
  per-stage breakdown, on-chip residency (Mode B), 30,000 PQClean-verified ML-DSA
  signing samples, controlled ablations (reducer, 8-BFU NTT DSP reports, scoreboard,
  4-poly forward-NTT batching, F7 host-rate sweep, DMA IP startup capture), and
  host transfer volumes.
- **Raw simulation logs** (`logs/`): 99 revision-1 RTL simulation logs covering all 18
  primary flows, 15 randomized multi-attempt ML-DSA signing runs, 6 cached-vs.-uncached
  `ExpandA` runs, 24 official NIST ACVP RTL runs, 18 invalid-input RTL runs, and 18
  F8/F9/F12-disabled ablation runs, plus supplementary ablation logs.
- **Provenance & integrity manifests** (`provenance/`, `SHA256SUMS.txt`): SHA-256 hashes
  of every bundled artifact, the official NIST ACVP-Server commit and input JSON hashes,
  and the SHA-256 hashes of the private RTL files used to generate all logs and reports.
- **Standalone Python verification & recalculation scripts** (`scripts/`): zero third-party
  dependencies (Python 3.9+ standard library only).

*Note:* Proprietary SystemVerilog RTL sources are not distributed in this repository;
`provenance/rtl_hashes.txt` records their exact SHA-256 digests across all experiments.

## Quick Verification (No Vivado Required)

Requires Python 3.9+ (standard library only):

```bash
python scripts/reproduce_all.py
```

This single command verifies:
1. `SHA256SUMS.txt` integrity across every file in the repository;
2. Exact reproduction of `data/r1/fourstate.csv` and `data/measurement_audit/all18.csv`
   from the 18 RTL simulation logs (`logs/r1_flows/`);
3. Exact reproduction of `data/r1/sign_segments.csv` and `sign_model.csv` from the 15
   multi-attempt signing RTL logs (`logs/r1_sign_segments/`, model error ≤ 0.01%);
4. Exact reproduction of ML-DSA signing latency distributions (`data/r1/sign_latency_stats.csv`)
   over 30,000 PQClean-verified signatures (`data/sign_stats/sign_samples.csv`);
5. Exact reproduction of host transfer volumes (`data/host_traffic/host_traffic.csv`)
   from `microprograms/` and `all18.csv`;
6. Exact reproduction of per-operation AT, summed ATP, UltraRAM accounting, and 8-point
   ENS sensitivity (`data/r1/atp_recalc.csv`, `data/r1/atp_sensitivity.csv`);
7. `PASS` verification across 855/855 NIST ACVP vectors, 24 ACVP RTL logs, 18 invalid-input
   RTL logs, 6 cached-`ExpandA` RTL logs, and 18 cycle-identical F8/F9/F12-off ablation logs.

## Manuscript-to-Artifact Map

| Manuscript Item | Artifact Files | Verification Script |
|---|---|---|
| Table 1 & Table 2 (Post-route reducer & feature ablations) | `data/reducer/`, `data/ntt_engine_dsp/`, `data/scoreboard_ab/`, `data/poly_last_in_ab/`, `logs/r1_noF8912_ablation/` | `scripts/reproduce_all.py` |
| Table 3 & Fig. 6 (Elapsed `C_FF` & four-state partition) | `data/r1/fourstate.csv`, `logs/r1_flows/` | `scripts/collect_r1_from_logs.py` |
| Table 4 & Fig. 6(d)–(e) (Per-stage breakdown) | `data/r1/stage_breakdown.csv`, `logs/r1_flows/` | `scripts/collect_r1_from_logs.py` |
| Table 5 (Mode B on-chip residency) | `data/accelerator_resident/resident_vs_fullflow.csv`, `FINAL_REPORT.md` | `scripts/reproduce_all.py` |
| Table 6 (Protocol boundary & matrix residency) | `data/accelerator_resident/protocol_scope.csv`, `TIMING_COUNTER_DEFINITIONS.md` | — |
| Table 7 (30,000-sig ML-DSA stats & cached `ExpandA`) | `data/sign_stats/sign_samples.csv`, `data/r1/sign_{segments,model,latency_stats}.csv`, `logs/r1_sign_segments/`, `logs/r1_cached_expandA/`, `fixtures/cached_expandA_pairs/` | `scripts/sign_latency_stats.py` |
| §5.4 (855/855 NIST ACVP & 18 invalid-input runs) | `fixtures/acvp/SOURCE.txt`, `fixtures/acvp/acvp_results.csv`, `logs/r1_acvp_rtl/`, `logs/r1_invalid_inputs/` | `scripts/reproduce_all.py` |
| Tables 8–11 (Kernel & system comparison, ATP & sensitivity) | `data/r1/atp_recalc.csv`, `data/r1/atp_sensitivity.csv`, `data/ntt_engine_dsp/` | `scripts/atp_recalc.py` |
| Table 12 & Fig. 8 (Host traffic & F7 pacing sweep) | `data/host_traffic/host_traffic.csv`, `data/f7_host_sweep/sweep.csv`, `data/dma_board/`, `microprograms/` | `scripts/host_traffic.py` |

## Official NIST ACVP-Server Vectors

The official FIPS 203/204 JSON suites are publicly hosted by NIST at
`https://github.com/usnistgov/ACVP-Server` (`gen-val/json-files`). The exact upstream
commit (`975de31eb83d87039ec88934fdc47d8c312b892d`) and SHA-256 digests of all five
input `internalProjection.json` files are recorded in `fixtures/acvp/SOURCE.txt`, and
all 855/855 per-vector outcomes are archived in `fixtures/acvp/acvp_results.csv`.
