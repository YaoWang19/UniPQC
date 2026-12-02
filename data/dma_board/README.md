# Test 6 — DMA startup, board evidence

The original ZCU104 capture is preserved and was re-analysed rather than
re-measured: `vivado_jobs/outbox/p19_dma_char_measure/ila_capture.csv`,
8192 ILA samples at 100 MHz, with `dma_char_measure.txt` recording the
bitstream, probe list and trigger condition.

Measured from the raw capture: the MM2S_LENGTH write handshake lands at
sample 256 and the first MM2S AXIS `tvalid` at sample 312, so **startup =
56 cycles = 560 ns**.  512 `tvalid & tready` beats x 8 bytes = 4096 bytes,
which confirms both the 64-bit stream width and the programmed length.

**Limitation, stated plainly: N = 1, at one transfer size (4096 B).**  The
plan asked for >= 10 captures at 1/2/4/8 KiB so a mean and spread could be
quoted.  That evidence does not exist and cannot be produced from the saved
data -- it needs the board.  Until then the paper may quote 56 cycles as a
single measurement with the measurement point above, but must not present it
as a mean, and must not attach a spread.
