# Mode-B post-route implementation result

The synthesizable resident-memory accelerator instance (`u_dut`) uses
29,849 LUT, 12,614 FF, 32 DSP48E2,
53 RAMB36E2 and 32 RAMB18E2
(138 RAMB18-equivalent). On xczu7ev-ffvc1156-2-e,
the completed routed checkpoint passes at 175.439 MHz
(5.700 ns) with WNS +0.140 ns.

The registered OOC harness adds 145 FF and no LUT, DSP, or BRAM; it is not
included in the accelerator resource row. The earlier 3.400-ns target failed
with WNS -2.160 ns. The successful 5.700-ns result is a timing-only recheck of
that same completed routed checkpoint, not a rerouted design.

The implemented DSP count is 32 rather than the original core's 35 because
the scoped arithmetic schedules do not drive `aux_wide`; tying that unused
host-side input to zero lets synthesis remove three inactive DSPs. Therefore
Mode B is a distinct resource/timing design point and cannot inherit the
original 29,219-LUT / 12,974-FF / 35-DSP / 32-RAMB18E2 row.
