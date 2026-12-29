# Small demonstrations (rungs 0-4)

Netlists: `demo/gen_demo.py` (run from `isa/`: `PYTHONPATH=..:. python3 ../world_1890_computer/demo/gen_demo.py ../world_1890_computer/demo/netlists`).
Counts: `NATIVE_WIND=1 sdloop chain native demo/netlists/rungN.netlist.txt 12` (native inhibit/OR mapper of NATIVE_MAP.md, checked on 12,800 random vectors; turns N0=29, N1=31, N2=6, Ni=8 as in WINDING.md).
Registers here are the CPU's kind: a loop of cores that circulates the bit every T phases (not the REGISTER.md ring-and-reader cell), so they need the clock running all the time.

| Rung | What | Cores | Windings | Turns | Wire (8 mm/turn) | T (phases) | Diodes (upper bound) |
|---|---|---|---|---|---|---|---|
| 0 | inhibit, OR, 2 delay cores (by hand, not mapped) | 4 | 14 | 278 | 2.2 m | - | 2 (inputs from switches need none) |
| 1 | one register bit with load | 3 | 12 | 220 | 1.8 m | 2 | 6 |
| 2 | half adder (sum, carry) | 9 | 31 | 626 | 5.0 m | 2 | 13 |
| 3 | half adder + full adder (2-bit add, switch inputs) | 29 | 102 | 2,028 | 16 m | 4 | 44 |
| 4 | A, B, S (2 bits each), carry flag, 3-state sequencer, 2-word diode ROM (1+1, 1+2) | 103 | 345 | 7,068 | 57 m | 6 | 139 + 4 ROM |

Counts above are the mapper's and EXCLUDE the switch-input cores (one per fan-out of 2) and the wiring of taps; the hand-drawn rungs below include them. The diode column above counted one diode per input winding; the schematics below use one diode stack per loop (loops can have two receivers), which is the right count. ROM: 2 word-line cores (ld AND sel, ld AND NOT sel), 4 diodes (a0 has 2, b0 1, b1 1), no sense cores because the bit lines feed the register input windings.
Rung 4 composition: 27 inhibit/NOT, 13 OR, 59 delay/buffer (padding for equal depth and the T = 6 loops), 4 ONE cores.

## Cores that are not 1890s tape: simulation with the Metglas MP1303P4AS numbers (2026-12-28)
Code: `sim/src/gate.rs` `demo_scan` (`sdloop chain demoscan`), env `DEMO_KPHI` (flux scale), `DEMO_KF` (threshold), `DEMO_KGS` (switching constant), `DEMO_KR` (loop resistance), `DEMO_KD` (diode drop), grids `DEMO_N0 N1 N2 NIX L DIODES`. Raw output: `demo/demo_scan_*.txt`. Test: the shared, buffered adder (ADDER.md result 3), both corners, then 30 random builds at book spreads and at 1.5x.

* Core scaled to the 4.6 uWb flux of the MP1303P4AS (14.4 x the 0.32 uWb of the model); threshold and switching constant left at the model's 0.21 At and 0.5075 At us (my reading of the Metglas coercive-force-versus-frequency table, not measured).
* **Same turns, same loop resistance, same diode: fails everywhere (0 of 324 designs).** A core with 14.4 x the flux gives 14.4 x the emf, so the old diode drop no longer blocks the reversible-flux noise on a ZERO.
* Check of the scaling: multiplying loop R, loop L and diode drop by 14.4 with the old turns (31/6/8) gives back the old margin, 0.774.
* **Passing design with one third of the turns:** N0 = 10 (clock mmf 2.93 At = 0.29 A), N1 = 12, N2 = 2, Ni = 3, loop resistance 2.8 ohm (model x1.6), series inductance 100 uH, diode drop 4.8 x the germanium model (3 silicon diodes in series; 5.5 x also works). Corner margin 0.834, 30 of 30 random builds at book spreads, 27 of 30 at 1.5 x. That is the same quality as the book design (adder7).
* Same family at half the turns (N1 = 15, N2 = 3, Ni = 4, R x3.6, diode x7.2, L 200 uH): margin 0.804; it needs more diodes. Below diode x3.4 nothing passes.
* **The window is narrow and moves with the core.** With the same design: switching constant x2 fails (-0.07), x0.5 passes only with L = 140 uH, threshold x0.5 passes only with switching constant x2, threshold x2 fails. So the series inductance (and the clock mmf) has to be tuned on the real cores: measure F0 and the switching constant first (the creep rig can do this), then retune L.
* Clock: per flipping core the winding emf is N0 x flux / switching time = 10 x 4.6 uWb / (about 2 us) = about 23 V. One series string per phase, so the drive needs a current pulse of 0.3 A with compliance of about 25 V times the number of cores that flip together (7 on string A of rung 2: use 40 V and a slower rise) — estimate, not simulated.
* Write winding on input cores (Nw = 10, Rw 27 ohm from a +9 V pulse, 0.33 A = 3.3 At) is **not simulated**: the simulation sets input cores directly.

## Schematics, rungs 0-2
`demo/schematics.py` (draws the SVGs, runs a behavioural check of the logic of all three rungs, prints the parts list and writes the wiring lists). Files: `demo/figures/rung0.svg`, `rung1.svg`, `rung2.svg`, `rungN_wiring.txt`.
Convention: circle = core; horizontal wires through it = signal windings, a dot marks the start of a winding (inhibit windings are wound opposite, dot at the far end); one diode stack of 3 in series per loop; clock windings are in one series string per phase (inset at the bottom).
Logic: rung 0: Y = (A and not B) or C. Rung 1: Q = (Q or LD) and not (LD and not D) (3 cores in a 2-phase loop). Rung 2: S = OR(A>B, B>A), C = A and not (not B) with a constant-ONE core for the NOT; IA, IA2 and IB, IB2 are copies written by a double-pole switch because of the fan-out limit of 2.

| | cores (incl. switch inputs) | windings | turns | wire | diodes | Rt 2.7R | Ls 100uH | Rw 22R | Rp 47R | switch poles |
|---|---|---|---|---|---|---|---|---|---|---|
| rung 0 | 7 (3 in + 4) | 23 | 197 | 1.6 m | 7 x 3 = 21 | 6 | 6 | 3 | 1 | 3 |
| rung 1 | 5 (2 in + 3) | 19 | 156 | 1.2 m | 6 x 3 = 18 | 5 | 5 | 2 | 1 | 2 |
| rung 2 | 11 (4 in + ONE + 6) | 38 | 318 | 2.5 m | 11 x 3 = 33 | 9 | 9 | 5 | 2 | 4 |

(Turns use the scaled design above: 10 / 12 / 2 / 3.) Rung 3 and 4 core counts from the mapper (29 and 103) need the same design; add 4 and 2 input cores. With the scaled turns the whole rung 4 would be about 105 cores x about 40 turns = about 4,000 turns; not re-counted.

## Rung 2 simulated as built (2026-12-28)
`sdloop rung2` (`sim/src/rung2.rs`, results `sim/rung2_results.txt`): all 11 cores, switch-written input cores, gated write path, clock, probe taps. With the 4.6 uWb core: clock 3.4 At (10 turns, 0.34 A) and 70 uH per loop give slow-corner ONE 1.00, ZERO 0.00 and 40 of 40 builds at book spreads, 100 of 100 at 1.5x, 97 of 100 at 2x. Finding: the write path has to be an open circuit while the core is read (a diode cannot block the read-induced current), hence the MOSFET in the schematics. Core threshold above about 1.5x the model (0.31 At) fails, so measure it first. Details and the bench procedure: `experiments/EXPERIMENT_DEMO_RUNGS.md`; parts: `experiments/BOM.md`.
Diodes: 5 x 1N4148 per loop, probe resistor 47 ohm, clock 34 units (0.38 A at 10 turns) after the silicon-diode and rung 1 multi-cycle simulations (sim/rung1_silicon_scan.txt); the rung 1 tap with 4.7 ohm failed.
Clock driver: use a MOSFET switch with a series resistor (150 ohm at 100 V for a 2x threshold), not a regulated sink; see experiments/EXPERIMENT_DEMO_RUNGS.md and sim/clockdrv_scan.txt, rung2_rser_scan.txt.
Clock driver with finite compliance (sim/rung2_driver_scan.txt): rail 100 V, current 0.3-1.5 A, 10 turns covers thresholds 1x-3x; 60 V only at 1x.
Retune scan for a higher core threshold (2026-12-28, `sim/rung2_retune_scan*.txt`): clock current must scale with the threshold (0.34 A at 1x, 0.7 A at 2x, 1.2 A at 3x) and L drop to 30-40 uH; phase length does not matter in the model. See experiments/EXPERIMENT_DEMO_RUNGS.md.
Values changed from the first scan: series inductance 100 -> 70 uH, write resistor 27 -> 22 ohm (+ MOSFET), clock 2.9 -> 3.4 At, write loop diode replaced by a MOSFET.

## Update 2026-12-28 (later): what the whole-CPU analog run says about these rungs
The rungs pass as simulated (rung 2 as built, rung 1 over 1,000 cycles). The whole-CPU analog run (netlist_sim/ANALOG.md) uses the same turns (10/12/2/3), 5 silicon diodes and 34-unit clock and found, over 38 levels, that
an inhibit/NOT core with a = ONE, b = ZERO outputs only 0.56-0.83 of full flux and the chain fails in closed loop; a restoring (delay) core after each inhibit/NOT fixes it in simulation. Rungs 3 and 4 have chains of 4-6 levels with
inhibit/NOT cores; this effect has not been looked for in them, and rung 4 is the first rung where it could show. If a rung misbehaves in the bench test, check the ONE level out of the inhibit/NOT cores first (probe tap), and expect to add a delay core
after them. Other turns ratios (N2/Ni 3/4, 3/5, 4/5, 1/2) and 8-12 diodes were tried in that run and did not help at this clock.

## Update 2026-12-28 (end): wiring and clock changes from the CPU run
The cause of the weak inhibit/NOT output was found (ANALOG.md, last section): two inhibit windings in one loop. This replaces the advice earlier on this page about adding delay cores. For anything built from these rungs:
* **A loop holding an inhibit (negative) winding holds only that winding**: its own diode stack and its own N1 winding on the sender. Check the rung 2 and rung 4 wiring lists (`demo/figures/rungN_wiring.txt`) for loops that put two inhibit windings, or an inhibit and another winding, in series;
  these are the ones to split. `sim/src/rung2.rs` shares one loop between two receivers (IA to G1 and DA); that loop has only positive windings, but the inhibit side was not checked there. Each split adds 5 diodes (BOM) and a 12-turn winding.
* **Clock: 45 units (5.1 A-turns), 0.51 A at 10 turns**, with 5 diodes per loop, in the CPU run; rung 2 as built used 34 units (0.34 A). The driver (MOSFET with series resistor from 100 V) must supply about 1.5x the current; recheck the resistor with `sim/clockdrv.rs` and the 1N4148's 450 mA repetitive peak (the CPU loops peak at 0.45-0.5 A).
