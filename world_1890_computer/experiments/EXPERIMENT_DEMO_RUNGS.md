# Experiment: demo rungs 0 to 2 (magnetic-core logic on the bench)

Purpose: find out whether real square-loop cores do what the simulation says. Rung 0 is the important one (a gate and a delay chain on real cores); rungs 1 and 2 add a register bit and a half adder. Parts: BOM.md section C. Safety: SAFETY.md (bench electronics). Schematics: `../demo/figures/rung0.svg`, `rung1.svg`, `rung2.svg` with wiring lists `rungN_wiring.txt`. Logic and counts: `../DEMO.md`.

## Design values (from the simulation, MP1303P4AS cores)
| quantity | value |
|---|---|
| clock winding N0 | 10 turns, pulse 0.38 A (3.8 At, N0eq 34) with the model threshold, 14 us, one series string per phase (A, B), same winding sense in every core |
| output winding N1 | 12 turns |
| data input N2 / inhibit Ni | 2 / 3 turns (inhibit wound opposite) |
| write winding Nw | 10 turns, +9 V through 22 ohm and a MOSFET |
| each logic loop | 70 uH (68 uH part) + 2.7 ohm + 5 1N4148 diodes in series |
| probe tap | N1 12 turns, 5 diodes, 47 ohm, scope (x10 probe) across the 47 ohm |
| clock timing | phase A (even levels) then phase B (odd levels), 14 us each; WRG pulse timed as phase B |

## Simulation of rung 2 as built (`../sim/src/rung2.rs`, `sdloop rung2`, results `../sim/rung2_results.txt`)
11 cores, switch-written inputs with the gated write path, clock strings, output taps. Core: flux 4.6 uWb, threshold 0.21 At, switching constant 0.5075 At us (model values, not measured).
* Design 26 (2.9 At clock) / 100 uH: both corners pass (slow-corner ONE 0.77), 40 of 40 random builds, 40 of 40 at 1.5x spreads.
* **Recommended: clock 30 units (3.4 At), 70 uH:** slow-corner ONE 1.00, ZERO 0.00; 40 of 40 at book spreads, 100 of 100 at 1.5x, 97 of 100 at 2x.
* Clock window: 22 to 34 units all pass at 100 uH (margin grows with clock); series inductance 50 to 100 uH works, 140 marginal, 200 fails.
* Write path: any +5 to +12 V and 10 to 100 ohm works (ONE 0.66 to 0.82 in the slow corner).
* **Finding: the write path must be an open circuit while the core is read.** The emf that the clock read induces in the write winding drives current in the same direction as the write current, so a series diode cannot block it. With the write winding left connected (diode, 22 ohm and a battery) the slow corner fails completely (ONE 0.00) and only 4 of 10 builds work. The drawing therefore uses a MOSFET whose body diode opposes the write current, gated by WRG through the switch.
* Core sensitivity (recommended design): switching constant x0.5 to x2 passes, x3 marginal (19 of 20); threshold x0.5 passes; **threshold x1.5 marginal (19 of 20), x2 fails** even with the clock raised to 5 to 6 units (0.12 to 0.57). So measure the core threshold first (the creep rig step 1); if it is above about 0.3 At at 14 us, the design needs retuning.
* **Retune for a higher core threshold (`../sim/rung2_retune_scan.txt`, `rung2_retune_scan2.txt`, 2026-12-28).** The datasheet puts the real threshold at 14 us near 0.3 to 0.4 At, about 1.5 to 2x the model, so I scanned threshold scale KF (x0.21 At), clock and inductance. Results (10 turns, 40 builds, slow corner ONE 1.00 unless noted):

| core threshold | clock mmf (at 10 turns) | series L | at book spreads | at 1.5x spreads |
|---|---|---|---|---|
| 1.0x (0.21 At) | 3.4 At (0.34 A) | 70 uH | 40/40 | 100/100 |
| 1.5x | 6.8 At (0.68 A) | 40-70 uH | 10/10 | not run |
| 2x (0.42 At) | 6.8 At (0.68 A) | 40 uH | 40/40 | 40/40 (worst ONE 0.63) |
| 2.5x | 11 At (1.1 A) | 40 uH | 40/40 | 40/40 (worst ONE 0.87) |
| 3x | 12 At (1.2 A) | 30-40 uH | 40/40 | 39-40/40 (worst ONE 0.43-0.75) |
| 4x | 18-22 At (1.8-2.2 A) | 30 uH | 40/40 | 40/40 (worst ONE 0.51-0.62) |

  So the design survives a higher threshold if the clock current is raised in proportion and the series inductance is lowered (70 uH fails at 2x unless the clock is 9 At). Longer phases (25, 40 us) made no difference to correctness in the model, so a phase longer than 14 us only buys a lower clock rail voltage (volt-seconds are fixed). The scan scales the threshold only; it does not model Hc falling with slower pulses, nor core heating at 1 to 2 A. Consequences for the BOM: adjustable clock current to about 1.2 A, power MOSFET and sense resistor rated for it, and 33 and 47 uH spare inductors.
* **Clock driver with finite compliance (`../sim/rung2_driver_scan.txt`, 2026-12-28).** The sim now drives each clock string from a rail V through 3 uH and 1 ohm, with a regulator that holds the commanded current while the rail allows and otherwise lets the string cores' back-emf limit it (it models the flux-linkage load, not the op-amp loop, gate drive or turn-off kick). 20 builds at book spreads, 7-core string A:

| core threshold | clock | turns | rail 25 / 40 / 60 / 100 V |
|---|---|---|---|
| 1x | 0.34 A | 10 | fail / fail / 20 of 20 (slow ONE 0.94) / 20 of 20 |
| 1x | 0.68 A | 5 | 20 of 20 (ONE 0.91) / 20 / 20 / 20 |
| 2x | 0.68 A | 10 | fail / fail / 20 of 20 (worst ZERO 0.15) / 20 of 20 |
| 2x | 1.35 A | 5 | marginal / 20 of 20 / 20 / 20 |
| 3x | 1.35 A | 10 | 20 of 20 / 20 / 20 (ONE 0.95) / 20 |
| 3x | 2.7 A | 5 | 20 of 20 (ONE 0.89) / 20 / 20 / 20 |

  Phase 14 or 40 us gives the same results. With unlimited compliance the string would ask for 450 V (1x, 10 turns) to 1,400 V (3x), but the cores simply flip more slowly from a limited rail and the logic still works. A 100 V rail with 10 turns covers 1x to 3x; the same result from 40 V needs 5 turns and twice the current. The model is not monotonic in rail voltage (3x passes at 15 V where 1x fails): treat the boundary as approximate. Not modelled: regulator stability, gate drive, turn-off flyback and MOSFET dissipation.
* **Clock driver as a circuit (`../sim/src/clockdrv.rs`, `sdloop clockdrv`, results `../sim/clockdrv_scan.txt`, `clockdrv_rser_scan.txt`, `rung2_rser_scan.txt`, 2026-12-28).** MOSFET (IRF640-like: K 2 A/V2, Vth 3.5 V, Ciss 1300 pF, Crss 130 pF, Coss plus stray 500 pF), string inductance, core back-emf from the flux model, flyback diode, 0.2 ns steps.
  * **A regulated (linear current sink) driver is the wrong choice.** While the 7 cores flip the rail is almost all back-emf and the current stays near 0.06 A with the MOSFET in triode, so the regulator winds its gate up; when the last core saturates the current surges to 2 to 4 times the command (an integrator without anti-windup reached 8 A). A clamp on the gate (1.2x the command) and a total string inductance of 10 to 20 uH bring the overshoot down to 20 to 190 percent, MOSFET energy per pulse is 12 to 190 uJ (the 3 uH case is the worst, 520 uJ at 3x), and the flyback diode is needed (without it the drain reaches 230 to 330 V on a 100 V rail). Loop gain Kc 2 per us is too slow (the flip takes 10 us); a 100 ohm gate resistor makes the overshoot worse (400 percent).
  * **Switch plus series resistor works and is simpler.** Gate hard on, series R sets the current after the flip (about (V - emf)/R). Logic result (40 builds, slow corner ONE 1.00 in every case, 1.5x spreads: worst ONE 0.83 to 0.94):

| core threshold | rail | series R | peak current | pulse on-time | rung 2 at book / 1.5x spreads |
|---|---|---|---|---|---|
| 1x | 60 V | 170 ohm | 0.35 A | 9 or 12 us | 40/40, 40/40 |
| 2x | 100 V | 150 ohm | 0.66 A | 9 or 12 us | 40/40, 40/40 |
| 3x | 100 V | 75 ohm | 1.3 A | 9 or 12 us | 40/40, 40/40 |

  * **Pulse length:** with the regulated model the logic needs the current on for at least 8 us at 100 V (the cores flip by 5.5 us); 6 us gives ONE 0.46, 5 us fails half the builds, 4 us all of them. Use 9 us or more.
  * **Dissipation:** it is in the resistor. At 100 V and 150 ohm, a 9 to 12 us pulse costs 0.4 to 0.6 mJ: 0.6 W per channel at 1 kHz, 3 W at 5 kHz, 20 W at the full 35 kHz clock (28 us cycle). Run the demo at 1 to 5 kHz (Pico timing) and use 5 W resistors. The MOSFET dissipates under 2 uJ per pulse.
  * **Not modelled:** the gate driver's own delay, supply sag across the reservoir (0.55 mJ per pulse at 10 uF is 0.1 V droop), ringing in the wiring, and the logic loops' back-coupling in the driver circuit.
* **Real 1N4148 diodes and the register bit (`../sim/rung2_silicon_scan.txt`, `rung1_scan.txt`, `rung1_silicon_scan.txt`, 2026-12-28).** New silicon diode model (1N4148 SPICE values IS 2.52 nA, N 1.752, RS 0.568 ohm, 4 pF; written from the commonly published values, not measured; the 4 ns recovery is far below the 50 ns step and is not resolved). New `sdloop rung1`: the 5-core register bit with write path, clocks and tap, run for hundreds to 1000 cycles (load 1, hold, load 0, hold, random loads and holds).
  * **Rung 2 is easy:** 2, 3, 4 or 5 diodes in series all give 40 of 40 at clock 26 to 40 units and L 40 to 100 uH (1 diode is marginal at 26). Peak loop current 0.26 A at clock 26, 0.30 A at 30, 0.40 A at 40 (the 1N4148 repetitive-peak rating is about 0.45 A: check the datasheet, and do not run the clock above 38 units).
  * **Rung 1 as I drew it failed.** The 12-turn tap on Q with a 4.7 ohm probe resistor draws signal away from the loop that feeds O: in the slow corner the stored ONE is lost on the first hold (51 of 100 cycles wrong) and 4 of 8 random builds fail. A probe resistor of 47 ohm or more fixes it (100 cycles, 8 of 8; 1000 cycles, 12 of 12 at book spreads, 11 of 12 at 1.5x spreads where one build grew a spurious ONE). The schematics now use 47 ohm.
  * **The register needs more diodes than the adder.** With 3 diodes the fast corner (low threshold, strong drive) lets the small ZERO noise of each read grow around the loop into a spurious ONE (11 to 89 wrong cycles in 200); 4 diodes: 11 of 12 builds; **5 diodes with clock 30 to 38 units: 12 of 12 builds, both corners, 150 to 1000 cycles**; 6 diodes needs clock 34 or more. The design now uses 5 diodes everywhere and clock 34 units (0.38 A at 10 turns).
  * With the unregulated driver (100 V, 150 ohm, 9 us) the register held for 300 cycles in 12 of 12 builds (with 3 diodes in that run).
* Probe voltages across 4.7 ohm (superseded by 47 ohm: ONE 11.8 V slow, 15 V fast; ZERO 0.4 V slow): ONE 1.06 V (slow) to 1.39 V (fast), ZERO 0.13 V (slow) to 0.63 V (fast). The ratio is about 2 in the fast corner, so read with a scope or integrate; do not use a fixed comparator level without checking.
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
