# Paper-safe accelerator-resident numbers

## Full-protocol headline flows

There is no paper-safe complete-protocol `C_RES` number for ML-KEM-1024
KeyGen/Encapsulation/Decapsulation or ML-DSA-65 KeyGen/Sign/Verify. Mode A is
not resident, while Mode B executes resident arithmetic schedules that omit or
externally precompute required protocol stages. The six existing C_FF values
must remain labelled `start_in -> done_o` ideal-interface measurements.

In particular, neither 129,540 nor 129,752 cycles is a complete resident
ML-DSA-65 Sign latency. The latter is a measured, first-attempt-accepted
resident arithmetic schedule with `attempt_count = 1`.

## Mode-B arithmetic-schedule validation

The following measured numbers may be reported only as resident execution of
the current arithmetic schedules, not as full ML-KEM/ML-DSA operations and not
in a full-flow SOTA latency table.

| Arithmetic schedule | Cycles | Latency at qualified 175.439 MHz (us) |
|---|---:|---:|
| ML-KEM-1024 KeyGen path | 42,791 | 243.909 |
| ML-KEM-1024 Encapsulation path | 53,634 | 305.714 |
| ML-KEM-1024 Decapsulation path | 66,068 | 376.588 |
| ML-DSA-65 KeyGen path | 81,782 | 466.157 |
| ML-DSA-65 Sign accepted-attempt path | 129,752 | 739.586 |
| ML-DSA-65 Verify path | 84,460 | 481.422 |

The Mode-B accelerator instance uses 29,849 LUT, 12,614 FF, 32 DSP48E2,
53 RAMB36E2, and 32 RAMB18E2 (138 RAMB18-equivalent). On
`xczu7ev-ffvc1156-2-e`, the routed design meets 5.700 ns with WNS +0.140 ns.
It does not meet the original 3.400-ns target; therefore no Mode-B latency is
reported at 294.1 MHz.

## Unchanged-core kernel claims

The unchanged 35-DSP UniPQC NTT engine was measured with operands preloaded
into its physical coefficient banks. No external bank, AUX, or SHAKE event
occurred during timing, and all 256 output coefficients were checked bit-exact
after timing.

| Operation | Cycles | Latency at 294.1 MHz (us) |
|---|---:|---:|
| ML-KEM forward NTT | 199 | 0.677 |
| ML-KEM INTT | 244 | 0.830 |
| ML-KEM basemul, complete six-step macro | 186 | 0.632 |
| ML-DSA forward NTT | 227 | 0.772 |
| ML-DSA pointwise multiplication | 47 | 0.160 |
| ML-DSA INTT | 272 | 0.925 |

These are kernel-level figures and require a matched kernel boundary for any
cross-work comparison.
