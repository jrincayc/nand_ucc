# Experiment: demo rungs 0 to 2 (magnetic-core logic on the bench)

Purpose: find out whether real square-loop cores do what the simulation says. Rung 0 is the important one (a gate and a delay chain on real cores); rungs 1 and 2 add a register bit and a half adder. Parts: BOM.md section C. Safety: SAFETY.md (bench electronics). Schematics: `../demo/figures/rung0.svg`, `rung1.svg`, `rung2.svg` with wiring lists `rungN_wiring.txt`. Logic and counts: `../DEMO.md`.

## Design values (from the simulation, MP1303P4AS cores)
| quantity | value |
|---|---|
| clock winding N0 | 10 turns, pulse 0.34 A (3.4 At), 14 us, one series string per phase (A, B), same winding sense in every core |
| output winding N1 | 12 turns |
| data input N2 / inhibit Ni | 2 / 3 turns (inhibit wound opposite) |
| write winding Nw | 10 turns, +9 V through 22 ohm and a MOSFET |
| each logic loop | 70 uH (68 uH part) + 2.7 ohm + 3 silicon diodes in series |
| probe tap | N1 12 turns, 3 diodes, 4.7 ohm, scope across the 4.7 ohm |
| clock timing | phase A (even levels) then phase B (odd levels), 14 us each; WRG pulse timed as phase B |

## Simulation of rung 2 as built (`../sim/src/rung2.rs`, `sdloop rung2`, results `../sim/rung2_results.txt`)
11 cores, switch-written inputs with the gated write path, clock strings, output taps. Core: flux 4.6 uWb, threshold 0.21 At, switching constant 0.5075 At us (model values, not measured).
* Design 26 (2.9 At clock) / 100 uH: both corners pass (slow-corner ONE 0.77), 40 of 40 random builds, 40 of 40 at 1.5x spreads.
* **Recommended: clock 30 units (3.4 At), 70 uH:** slow-corner ONE 1.00, ZERO 0.00; 40 of 40 at book spreads, 100 of 100 at 1.5x, 97 of 100 at 2x.
* Clock window: 22 to 34 units all pass at 100 uH (margin grows with clock); series inductance 50 to 100 uH works, 140 marginal, 200 fails.
* Write path: any +5 to +12 V and 10 to 100 ohm works (ONE 0.66 to 0.82 in the slow corner).
* **Finding: the write path must be an open circuit while the core is read.** The emf that the clock read induces in the write winding drives current in the same direction as the write current, so a series diode cannot block it. With the write winding left connected (diode, 22 ohm and a battery) the slow corner fails completely (ONE 0.00) and only 4 of 10 builds work. The drawing therefore uses a MOSFET whose body diode opposes the write current, gated by WRG through the switch.
* Core sensitivity (recommended design): switching constant x0.5 to x2 passes, x3 marginal (19 of 20); threshold x0.5 passes; **threshold x1.5 marginal (19 of 20), x2 fails** even with the clock raised to 5 to 6 units (0.12 to 0.57). So measure the core threshold first (the creep rig step 1); if it is above about 0.3 At at 14 us, the design needs retuning.
* Probe voltages across 4.7 ohm: ONE 1.06 V (slow) to 1.39 V (fast), ZERO 0.13 V (slow) to 0.63 V (fast). The ratio is about 2 in the fast corner, so read with a scope or integrate; do not use a fixed comparator level without checking.
* Not simulated: the clock driver itself (the sim uses an ideal current source), wiring inductance and capacitance, supply droop, stray coupling between windings.

## Build
1. Wind the cores one at a time, tape marks for the dot of each winding. Order: clock (10), output (12), inputs, write (10 on input cores), tap (12 on outputs). Keep windings neat; leakage inductance is part of the 70 uH budget.
2. Check each core with the creep rig first if you can: threshold at 14 us and full flux (step 1 of EXPERIMENT_CORE_CREEP.md). Note which cores are outliers.
3. Wire rung 0 first (schematic `rung0.svg`). Clock string A: IA, IB, IC, G2. String B: G1, D1, Y.
4. Power up with the clock current set low (0.1 A) and raise it to 0.34 A while watching the tap.

## Tests
* Rung 0: Y = (A and not B) or C. Eight input states; read Y three phases after the inputs are written.
* Rung 1: Q = LD ? D : Q. Load 1, hold, load 0, hold; confirm the bit recirculates for 1000 cycles without loss.
* Rung 2: S = A xor B, C = A and B, four input states. 1+1 gives S = 0, C = 1.
* Record for each: the two phase pulses (current), the WRG pulse, the probe voltages for ONE and ZERO, and whether the result changes with clock current (0.25 to 0.45 A) and with the series inductor (47, 68, 100 uH).

## What the result decides
* Works as simulated: the design values stand; scale up to rungs 3 and 4 (`../DEMO.md`).
* Works only in a narrow clock window or only with a different inductor: report the window; the sim's inductance and clock axes shift with the real threshold and switching constant (`../DEMO.md`, sensitivity).
* Does not work at all: the first suspects are the diode drop (try 2 and 4 diodes in series), the threshold of the cores, and the write path (check that the write loop is open during clock reads).
