# UniPQC strict accelerator-resident benchmark report

## Executive decision

No complete-protocol accelerator-resident (`C_RES`) latency is currently
available for the six requested ML-KEM-1024 and ML-DSA-65 flows. Mode A proves
that the original 35-DSP core requires external intermediate round trips.
Mode B removes those round trips for the existing arithmetic schedules with a
synthesizable resident-memory wrapper, and all six schedules pass bit-exact
simulation, but the schedules still omit or externally precompute required
protocol hashing, encoding, comparison, selection, and final-result stages.

Consequently, the Mode-B cycle counts below are measured
`MODE_B_RESIDENT_ARITHMETIC_SCHEDULE` results, not ML-KEM/ML-DSA full-protocol
`C_RES` results. This distinction is mandatory for paper use.

## Complete-protocol conclusion

| Flow | Current C_FF cycles | C_FF at 294.1 MHz (us) | Complete-protocol resident feasible? | C_RES cycles | C_RES latency | Boundary note |
|---|---:|---:|---|---:|---:|---|
| ML-KEM-1024 KeyGen | 42,696 | 145.175 | NO | N/A | N/A | Missing G(d\|\|k), complete key encoding/storage |
| ML-KEM-1024 Encapsulation | 53,523 | 181.989 | NO | N/A | N/A | Missing H(ek), G, KDF/shared-secret production |
| ML-KEM-1024 Decapsulation | 65,944 | 224.223 | NO | N/A | N/A | Missing FO hash, ciphertext compare, constant-time select, shared secret |
| ML-DSA-65 KeyGen | 81,607 | 277.480 | NO | N/A | N/A | Missing H(xi), key encoding, tr=H(pk) |
| ML-DSA-65 Sign | 129,540 | 440.462 | NO | N/A | N/A | One accepted arithmetic attempt only; protocol hash/encode/hint-weight stages absent |
| ML-DSA-65 Verify | 84,317 | 286.695 | NO | N/A | N/A | Challenge generation, hashes, encoding, and equality verdict absent |

`C_FF` is the existing `start_in -> done_o` ideal-interface measurement and is
retained unchanged. `C_IF` remains interface-active occupancy. No value in this
package is calculated as `C_FF - C_IF`.

## Mode-B resident arithmetic schedules

The Mode-B timer begins with all schedule operands, descriptors, instructions,
and SHAKE episodes already in synthesized local storage. It runs continuously
from `start_in` through `done_o`. Final readback and golden comparison occur
after timing. During the timed window, all bank, AUX, and SHAKE traffic is
served by real wrapper-local storage and remains included in elapsed cycles;
timed external host events are zero.

| Flow | Arithmetic-resident cycles | Post-route latency at 175.439 MHz (us) | Delta from C_FF cycles | Buffers/words checked | Result |
|---|---:|---:|---:|---:|---|
| ML-KEM-1024 KeyGen | 42,791 | 243.909 | +95 | 10,496 | PASS |
| ML-KEM-1024 Encapsulation | 53,634 | 305.714 | +111 | 14,592 | PASS |
| ML-KEM-1024 Decapsulation | 66,068 | 376.588 | +124 | 20,224 | PASS |
| ML-DSA-65 KeyGen | 81,782 | 466.157 | +175 | 19,712 | PASS |
| ML-DSA-65 Sign | 129,752 | 739.586 | +212 | 34,560 | PASS, attempt_count=1 |
| ML-DSA-65 Verify | 84,460 | 481.422 | +143 | 23,296 | PASS |

The positive cycle deltas are real wrapper sequencing/prefetch overhead. No
interface cycles were removed. The Sign fixture is first-attempt accepted, but
it is still only the arithmetic portion of ML-DSA.Sign because the missing
stages listed in `protocol_scope.csv` are outside its schedule.

## Post-route Mode-B design point

The accelerator instance (`u_dut`) in the completed routed design uses:

| LUT | FF | DSP48E2 | RAMB36E2 | RAMB18E2 | RAMB18 equivalent | Qualified clock | WNS |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 29,849 | 12,614 | 32 | 53 | 32 | 138 | 175.439 MHz (5.700 ns) | +0.140 ns |

Device: `xczu7ev-ffvc1156-2-e`; Vivado 2025.2. The 3.400-ns target failed
with WNS -2.160 ns, so Mode-B latency is not reported at 294.1 MHz. The
5.700-ns result comes from a timing-only recheck of the same routed DCP. The
registered OOC harness adds 145 FF and no LUT/DSP/BRAM and is excluded from
the accelerator row.

Mode B cannot reuse the original 29,219-LUT / 12,974-FF / 35-DSP48E2 /
32-RAMB18E2 / 294.1-MHz row. Its 32-DSP count reflects synthesis removal of
three `aux_wide` DSPs that are undriven in this scoped arithmetic design. This
pruning is another reason it must not be presented as a complete-protocol
replacement core.

## Functional evidence

For all six Mode-B arithmetic schedules:

- every stored coefficient/word checked by the original fixture is bit-exact;
- timed external host events, memory-port conflicts, bad opcodes, buffer
  errors, and RTL assertion failures are zero;
- actual bank/AUX/SHAKE transfers and engine back-pressure remain counted;
- no software/golden data is injected after `start_in`;
- final comparison is performed only after `done_o`.

This does not establish equality of final encoded keys, ciphertexts, shared
secrets, signatures, or verification verdicts because the frozen schedules do
not produce all of those complete protocol outputs.

## Required audit answers

**Q1 — Can these resident numbers be placed in the same full-flow performance
table as KaLi or accelerator-boundary literature? NO.** The Mode-A core is not
resident; Mode B is resident only for incomplete arithmetic schedules. A
full-flow table would compare different algorithmic work and, for KaLi,
different specification generations. Only matched kernel-level comparisons
with identical work and boundaries are defensible.

**Q2 — Did the resident benchmark change the existing 35-DSP UniPQC RTL? YES
for Mode B; NO for Mode A.** Mode B adds resident sideband signals, a
synthesizable local-memory wrapper, descriptor/SHAKE storage, stream
sequencers, strict counters, and a registered OOC harness. Its independent
post-route resource/timing row is reported above. The original Mode-A core and
its existing C_FF numbers remain unchanged.

**Q3 — Did timed-region arithmetic intermediate data come from
software/golden/testbench precomputation? NO for the six Mode-B arithmetic
schedules.** After timing starts, producers and consumers communicate only
through synthesized local storage/paths. However, some values required by the
complete protocols are precomputed before timing or absent entirely. Since no
complete-protocol resident number is claimed, there is no paper-eligible
full-flow `C_RES` result for which the stronger full-protocol answer can yet be
asserted.

## Mode-A kernel results retained

The unchanged core's six strict NTT-family kernel measurements remain valid at
294.1 MHz: ML-KEM forward NTT 199 cycles, INTT 244 cycles, basemul 186 cycles;
ML-DSA forward NTT 227 cycles, pointwise multiplication 47 cycles, and INTT
272 cycles. These are kernel-level numbers only.
