# Mode-B accelerator-resident arithmetic-schedule results

All six simulations use the synthesizable resident-memory wrapper and the
pseudo-Mersenne arithmetic RTL. Configuration is complete before
`start_in`; final readback and the `gold.hex` comparison occur after `done_o`.
No host configuration/read occurs in the timed window. Bank, AUX, and SHAKE
episode movement remains in the cycle count but is served by synthesized
wrapper-local storage.

These are **not complete-protocol C_RES numbers**. The frozen schedules omit
or host-precompute protocol hashes, encodings, FO logic, signature encoding,
and/or final comparison stages as listed in `protocol_scope.csv`.

Post-route timing passes at 175.439 MHz (5.700 ns, WNS +0.140 ns). The 294.1-MHz target did
not meet timing for this Mode-B design and is not used to report its latency.

| Flow | Resident arithmetic cycles | us at 175.439 MHz | C_FF cycles | Delta | Checked | Result |
|---|---:|---:|---:|---:|---:|---|
| ML-KEM-1024 KeyGen | 42,791 | 243.909 | 42,696 | +95 | 10,496 | PASS |
| ML-KEM-1024 Encapsulation | 53,634 | 305.714 | 53,523 | +111 | 14,592 | PASS |
| ML-KEM-1024 Decapsulation | 66,068 | 376.588 | 65,944 | +124 | 20,224 | PASS |
| ML-DSA-65 KeyGen | 81,782 | 466.157 | 81,607 | +175 | 19,712 | PASS |
| ML-DSA-65 Sign | 129,752 | 739.586 | 129,540 | +212 | 34,560 | PASS |
| ML-DSA-65 Verify | 84,460 | 481.422 | 84,317 | +143 | 23,296 | PASS |

The positive deltas are real wrapper scheduling/prefetch overhead; no
interface-active cycles were subtracted. ML-DSA-65 Sign runs the full
frozen arithmetic schedule for one accepted attempt (`attempt_count = 1`).
The C_FF reference latency remains associated with the original 294.1-MHz
core; comparing cycle counts is more meaningful than comparing the two
latencies because Mode B is a different post-route design point.
