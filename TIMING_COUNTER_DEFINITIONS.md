# Formal Timing-Counter and Boundary Definitions

This document defines every cycle counter, activity predicate, and derived metric
reported in the revised manuscript (*UniPQC: A Unified Programmable ML-KEM/ML-DSA
FPGA Coprocessor with Interface- and Host-Rate-Aware Evaluation*, §§5.1–5.6).

## 1. Elapsed Polynomial-Path Latency (`C_FF`)

- **Measurement window**: Single testbench clock counter spanning assertion of
  `start_in` to assertion of `done_o` on the same functional simulation run that
  checks all intermediate buffers bit-for-bit against the FIPS 203/204 flow model.
- **Input/output boundary conditions**:
  - Microprograms and host-resident operand buffers are preloaded before `start_in`.
  - Bank-load data is ready without external source stalls.
  - Auxiliary inputs remain valid until accepted (`aux_in_ready`).
  - No artificial pacing is injected (except in the F7 sweep of §5.6).
- **Clock conversion**: `T_FF (µs) = C_FF / 294.1`, using the post-route qualified
  frequency of `294.1 MHz` (`3.400 ns` period, ZCU104 `xczu7ev-ffvc1156-2-e`).
- **Protocol scope**: `C_FF` measures the polynomial-path schedule and excludes
  host-side protocol hashing (`G`, `H`, `tr`, `μ`, in-loop `w1Encode`/`c̃`),
  byte encoding/decoding, key/ciphertext validation, and ML-KEM Fujisaki–Okamoto
  comparison/selection (Table 6). `C_FF` is therefore a lower bound on
  complete-protocol latency.

## 2. Compute and Interface Predicates & Four-State Partition

All predicates are sampled on the same rising clock edge within `[start_in, done_o]`:

- **Compute predicate (`comp`)**:
  `comp = ntt_busy | aux_busy | keccak_permute_busy`
  where `keccak_permute_busy` tracks the Keccak-f[1600] permutation core's actual
  busy signal (rather than the SHAKE wrapper FSM's non-idle flag, which stays
  high during squeeze-ready waits).
- **Interface predicate (`iface`)**:
  `iface = bank_load_beat | bank_store_beat | aux_in_beat | aux_out_beat`
  (accepted beats on the monitored bank and auxiliary ports; SHAKE absorb beats
  are counted separately).
- **Exact four-state partition** (Table 3, `data/r1/fourstate.csv`):
  1. `iface_only`   = `iface & ~comp`
  2. `overlap`      = `iface &  comp`
  3. `compute_only` = `~iface & comp`
  4. `idle`         = `~iface & ~comp`

  Identity enforced on every run:
  `iface_only + overlap + compute_only + idle == C_FF`.

- **Relation to subtracted interval (Eq. 5)**:
  `C_IF = iface_only + overlap`, hence
  `C_FF - C_IF = compute_only + idle`.
  Because this subtraction discards all concurrent compute–transfer overlap
  (`10.6–18.2%` of `C_FF`) while retaining idle cycles, elapsed latency is
  evaluated exclusively using direct start-to-done `C_FF`.

## 3. Per-Stage Activity Counters (Table 4)

The individual stage counters in `data/r1/stage_breakdown.csv` record active
cycles for `ntt_busy`, `keccak_permute`, `aux_sampler`, `aux_other`,
`bank_load`, `bank_store`, `aux_in`, and `aux_out`. Because stages may execute
concurrently, stage shares do not sum to 100% of `C_FF`.

## 4. ML-DSA Signing Segment Timestamps (Eq. 6, Table 7)

The testbench records cycle-accurate `SEG,<cycle>,<pc>,<event>,<arg>` stamps on
`FLAG_CLR`, `BR_EXIT`, and `HALT`. For an arithmetic run accepting on attempt `k`:

- `setup`    = cycle of first `FLAG_CLR`
- `rej_i`    = `FLAG_CLR[i+1] - FLAG_CLR[i]` for `i = 1 .. k-1`
- `acc_head` = `BR_EXIT_1 - FLAG_CLR[k]`
- `acc_tail` = `BR_EXIT_2 - BR_EXIT_1`
- `final`    = `HALT - BR_EXIT_2`
- `drain`    = `C_FF - HALT`

Exact partition verified on all 15 RTL runs (`logs/r1_sign_segments/`):
`setup + sum(rej_i) + acc_head + acc_tail + final + drain == C_FF`.

## 5. ENS Proxy, Area–Time, and Host-Traffic Packing (Eq. 7, Tables 9–12)

- **ENS proxy**: `ENS = LUT/4 + FF/8 + w_B * BRAM36 + w_D * DSP`, with nominal
  weights `w_B = 200, w_D = 100` (Guo & Li, TCAS-I 2023; LightHD, IEEE TC 2026)
  and each `RAMB18E2` counted as `0.5 BRAM36`. Capacity sensitivity adds
  `1 URAM288 = 8 BRAM36` equivalents (`ENS = 15,626.5 -> 17,226.5`).
- **Host traffic packing**:
  - `W32`: 4 bytes per 23-bit coefficient (`bank_load`, `bank_store`, `aux_in`, `aux_out`).
  - `P24`: 3 bytes per 23-bit coefficient (dense 24-bit tokens).
  - `SHAKE absorb`: 8 bytes per 64-bit lane beat (both conventions).
  - `Program load`: 4 bytes per 32-bit instruction word (one-time, reported separately).
