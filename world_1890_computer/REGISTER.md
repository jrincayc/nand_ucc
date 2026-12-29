> Status 2026-12-28: the margins and yields on this page are for the BOOK cores (0.32 uWb, N0 29, N1 31, germanium or Cu2O diodes), not for the demo's Metglas-class cores with silicon diodes
> (N0 10, N1 12, N2 2, Ni 3; see MODEL.md, DEMO.md). The demo's register bit is the rung 1 loop of cores (`sim/src/rung1.rs`), not this ring-and-reader cell. The whole-CPU analog run (netlist_sim/ANALOG.md)
> found a weakness these tests did not show: an inhibit gate with a = ONE, b = ZERO outputs only 0.56-0.83 of full flux, and the next stage can misread it. Margins here were measured over short circuits and a 0.5 pass line.

# One-bit register with write enable, read port, and power-off storage

Simulated with `sim/` (`sdloop chain register`, output `sim/register_results.txt`). Builds on MEMORY.md.

## Register bit (13 cores)

- Ring: G1 = G2 or S, G2 = G1 and not R (see MEMORY.md).
- Write control from data D and write-enable W: R = W and not D (inhibit), S = W and not R = W and D (inhibit). Two copies of the R gate (one drives the ring, one drives the S gate) and a delay core for W, so no input loop has two receivers.
- Read port: reader core Q on G1's loop (fan-out 2 on that loop), then a next-stage core Z standing in for the consumer.
- 13 cores: 5 input cores (W, D copies), 3 gates (Ra, Rb, S), 1 delay core, ring G1/G2, reader Q, next stage Z. Reads and writes happen every cycle: a read sees the state before that cycle's write.
- Test (526 cycles, S = 0.9, N1=31, N2=6, inhibit 8): 120 random cycles of write 0 / write 1 / "data present but W = 0, must not write", then write 1 + 200 holds, write 0 + 200 holds, with the clock stopped (below) during the holds. Slow and fast corners, then random builds.

| Diode | Best design | Corner margin | Random, book spreads | Random, 1.5x book spreads |
|---|---|---|---|---|
| Germanium | N0=29, L=60 uH, G1 loop 31 turns | 0.85 | 30 of 30 | 29 of 30 |
| Copper oxide 0.2 cm2 | N0=29, L=60 uH, G1 loop 31 turns | 0.82 | 29 of 30 | 27 of 30 |

15 of 27 (germanium) and 16 of 27 (copper oxide) settings pass at 0.5. The fan-out 2 on G1's loop needed no extra turns (31 works, 36 about equal).

## Power-off storage

The ring cell is already non-volatile in this model, if the clock stops at a phase boundary: the bit sits as remanent flux in one ring core (G1 after the odd phase, G2 after the even phase) and the other core is empty. Tested by stopping the drive for 20 phase lengths before an even phase (bit in G1) and before an odd phase (bit in G2), every few cycles during the 300-cycle holds, then resuming:

- Ring cell alone: corner margin 0.98 (germanium and copper oxide) with the clock stops.
- Register bit: results above include the stops.

Limits of this result (the model is the weak point):
- The model has no thermal, mechanical or time decay of remanent flux (square-loop cores like Meyerhoff's do hold state for years in practice, the book discusses stored state, but I have not checked drift numbers). Stray fields, vibration and temperature are not modelled.
- Stopping mid-phase (a real power cut) was not tested. A restart must resume from a phase boundary, or the bit could be lost; so the clock circuit needs to stop and start cleanly (for example finish the current phase).
- The loop currents are zero while idle, so nothing leaks; but the diode (copper oxide) is also assumed to have no reverse leakage at zero bias. At zero bias there is no leak by definition.
- A bit with no clock is also available by simpler means: a single core (flux up or down), read by driving it and writing back. This is what the ring does anyway, so no separate design.

## Cost

- One register bit: 13 cores as built here (5 are input copies shared across a word if D and W come from a bus; 3 gates + 1 delay are per-bit write control; ring + reader are the 3 storage cores).
- Rough per-bit with shared write-enable: ring 2 + reader 1 + R/S gates 3 + delay 1 + D copies 2 = about 9 cores. A word of 16 bits is about 150 cores. Not optimised.
