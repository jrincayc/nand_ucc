> Status 2026-12-28: the margins and yields on this page are for the BOOK cores (0.32 uWb, N0 29, N1 31, germanium or Cu2O diodes), not for the demo's Metglas-class cores with silicon diodes
> (N0 10, N1 12, N2 2, Ni 3; see MODEL.md, DEMO.md). The demo's register bit is the rung 1 loop of cores (`sim/src/rung1.rs`), not this ring-and-reader cell. The whole-CPU analog run (netlist_sim/ANALOG.md)
> found a weakness these tests did not show: an inhibit gate with a = ONE, b = ZERO outputs only 0.56-0.83 of full flux, and the next stage can misread it. Margins here were measured over short circuits and a 0.5 pass line.

# One-bit memory: a two-core ring

Simulated with `sim/` (`sdloop chain memory`, output `sim/memory_results.txt`). Diagram: `MEMORY_CELL.svg`.

## Circuit

Two cores, G1 (even clock phase) and G2 (odd phase), joined in a ring by single-diode loops:

- G2 = G1 and not R (inhibit: R's loop is wound against).
- G1 = G2 or S (OR: S's loop is wound with it).
- S and R are input cores; S is read on the odd phase and R on the even phase, so they arrive when G1/G2 are waiting.

The bit is a ONE or ZERO in the ring that goes round once per clock cycle (2 phases) and is regenerated at every step: no leakage accumulates as long as the clock runs. Write 1 = pulse S. Write 0 = pulse R. Hold = neither. (S and R at the same time was not tested.)

## Result

Test: 702 cycles, a random mix of hold/set/reset for 100 cycles, then set + 300 holds, then reset + 300 holds. Ring core G1 is read after every cycle. Slow and fast corners, then random builds. S = 0.9, N1 = 31, N2 = 6.

| Diode | Best design | Corner margin | Random, book spreads | Random, 1.5x book spreads |
|---|---|---|---|---|
| Germanium | N0=38, L=40 uH, inhibit 8 | 0.98 | 30 of 30 | 28 of 30 |
| Copper oxide 0.2 cm2 | N0=29, L=60 uH, inhibit 8 | 0.98 | 30 of 30 | 30 of 30 |

24 of 36 settings (germanium) and 21 of 36 (copper oxide) pass at 0.5, so it is not delicate. The memory is easier than the adder because there is no fan-out and the same two cores are rewritten every cycle.

## What this does not cover

- Reading the bit: the ring core would need a third loop (fan-out 2: ring and reader), as in the adder buffer. Not simulated here.
- Write control: S and R must be made from data D and write-enable W (S = D and W, R = not D and W): about 3 more gates per bit, or share them over a word.
- Holds were 300 cycles, not years. Clock stops lose the bit unless the cores keep flux (they do, square-loop cores hold state when not driven, but both ring cores alternately sit empty or full; stopping the clock between phases is not tested).
- This is dynamic (needs the clock). For a bit that survives power off, one core with no ring is the usual magnetic-core store; not designed yet.
- Cost per bit: 2 ring cores + 2 input cores + write gates. For bulk storage the plan is paper tape/cards or a core plane; this cell is for registers.
