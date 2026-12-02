# Test 4 — `poly_last_in` 4-poly batching

## dsa44_keygen.csv is deliberately absent

The plan asked for a full ML-DSA KeyGen A/B with batching enabled and
disabled.  It cannot be run honestly, for a reason the unit bench measures:

* `ntt_batch4.csv` — batching is correct for **forward NTT only**
  (0 coefficient errors, both moduli).  Batched INTT returns wrong
  coefficients (1023 / 1024 errors) and batched PWM never asserts `done_o`
  (times out at 16001 cycles).  `ntt_engine_cg_p8.sv` says so itself at
  simulation time: `batch poly_last=3 ignored for kind 1 -- batch is only
  verified for NTT (job p274)`.

  A KeyGen program with batching enabled would therefore either produce
  wrong results or hang, so the "enabled" arm has no valid cycle count to
  report.

* `microprogram_scan.csv` — no shipped program enables it anyway.  Decoding
  all 35 `verification/unit/*/prog.hex` gives 2209 batchable instructions
  (`OP_NTT`, `OP_INTT`, `OP_PWM`, `OP_POLY_ADD`) and **0** with
  `arg0[1:0] != 0`.  Every latency number in the campaign is already the
  single-poly path, so the "disabled" arm is the campaign itself.

## Bound on what the mechanism could give end to end

Measured, from `../measurement_audit/all18.csv`: ML-DSA-44 KeyGen is 45150
cycles with the NTT engine busy for 3460 of them (7.66%).  Even if every NTT
op were 4-way batched and the whole engine-level saving fell on the critical
path, the flow-level saving could not exceed 3460 x 0.326 = 1128 cycles,
i.e. 2.5% of KeyGen latency.
