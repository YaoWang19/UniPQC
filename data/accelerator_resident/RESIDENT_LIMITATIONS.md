# Mode-A full-flow resident limitations

Machine-readable detail is in `resident_limitations.csv` (29 independently
identified blocker rows). No Mode-A full-flow `C_RES` is reported.

## Common structural blockers

1. **Local SHAKE absorb source is absent.** `OP_SHAKE_ABS` consumes only the
   host-facing `shake_abs_lane_*` interface. Primary inputs therefore cannot be
   preloaded and then absorbed locally after the timer begins.
2. **Sampler result storage is absent.** F7 supplies sampler input on chip, but
   sampled coefficients leave through `aux_out`; there is no sampler-to-bank
   write path.
3. **AUX-to-memory and memory-to-AUX paths are absent.** Non-sampler AUX
   operations consume `aux_in_data` (and sometimes external `aux_z_stream`) and
   emit `aux_out_data`. An NTT-bank result cannot directly become an AUX
   operand, nor can an AUX result become an NTT-bank operand.
4. **General storage is limited to eight polynomials.** Re-scheduling or
   on-demand matrix regeneration may reduce liveness, so this number is not
   used as the sole impossibility proof. It does, however, prevent preloading
   large primary keys such as the 17 secret-key polynomials used by the Sign
   fixture, even before scratch space is reserved.
5. **The current fixtures omit protocol stages.** A fast local memory wrapper
   alone would not turn the current programs into complete ML-KEM/ML-DSA.

## First blockers and additional flow-specific work

| Flow | First blocking PC | Immediate reason | Additional protocol work outside the fixture |
|---|---:|---|---|
| ML-KEM-1024 KeyGen | 1 (`OP_SHAKE_ABS`) | no local seed/byte source for Keccak | G(d||k), ek/dk encoding and local result storage |
| ML-KEM-1024 Encaps | 1 (`OP_SHAKE_ABS`) | no local pk/seed byte source for Keccak | H(ek), G(m||H(ek)), KDF/shared-secret output |
| ML-KEM-1024 Decaps | 0 (`OP_DECOMPRESS`) | ciphertext is streamed through external AUX after `start_in` | FO recomputation hash, c'/c compare, constant-time K'/Kbar selection |
| ML-DSA-65 KeyGen | 1 (`OP_SHAKE_ABS`) | no local xi/seed byte source for Keccak | H(xi), pk/sk encoding, tr=H(pk) |
| ML-DSA-65 Sign | 1 (`OP_SHAKE_ABS`) | no local rho/key byte source; later host-computed c_tilde | mu/rho'', w1Encode/c_tilde, hint-weight rejection, sigEncode |
| ML-DSA-65 Verify | 1 (`OP_SHAKE_ABS`) | no local rho/key byte source | SampleInBall(c_tilde), mu and c_tilde' hashes, final equality verdict |

## Remaining architecture needed for complete-protocol residency

Mode B now implements synthesizable coefficient storage, SHAKE episode
storage, bank/AUX routing, and flow-aware descriptors. The following work is
still required before any complete-protocol `C_RES` claim is possible:

- complete protocol hashing, packing/unpacking, comparison, rejection, and
  result selection for the claimed flow;
- local representation and production of the final encoded key, ciphertext,
  shared-secret, signature, and verification outputs;
- complete end-to-end functional fixtures that check those outputs rather
  than only the stored arithmetic buffers.

The partial Mode-B implementation already constitutes a new design point; its
post-route resource and timing results are in `modeb_postroute_results.csv`.
It still has no resident full-protocol cycle number.

## Consequence for current paper numbers

- `C_FF` remains the measured `start_in -> done_o` ideal-interface value.
- `C_IF` remains an interface-active occupancy metric.
- `C_RES` is **undefined** for all six full flows on current RTL.
- `C_RES = C_FF - C_IF` is never formed.

Only separately measured kernel-resident results may be compared at kernel
level; they must not be labelled full ML-KEM/ML-DSA latency.
