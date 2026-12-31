

## Matrix-supported profiles in gen_cpu.py (added 2026-12-29)

`PROFILE=orthonol` or `PROFILE=ferrite` (default `demo`; `BOOK=1` = `PROFILE=book`) selects a row of the material matrix. Outputs go to `cad/cpu/out_<profile>/` (CPU) and `out_<profile>_memsel/`, `out_<profile>_memout/`. The placement and wire list are identical to the other profiles (verify_tables.py passes: 23 taps, 57 register inputs); only turns, wire, strings and power change.

| profile | core | clock turns | signal turns (out/data/inhibit) | clock At | E per flip | cores per string | CPU strings | CPU rail power | memsel strings / W | memout strings / W |
|---|---|---|---|---|---|---|---|---|---|---|
| book (not in matrix) | 0.32 uWb | 29 | 31/6/8 | 5.1 | 1.6 uJ | 70 | 87 | 301 W | 20 | 13 |
| demo | 4.6 uWb | 10 | 12/2/3 | 5.1 | 23 uJ | 14 | 372 | 3.7 kW | | |
| orthonol + 2 cm2 Cu2O | 4.608 uWb | 11 | 12/2/3 | 4.368 | 20 uJ | 13 | 399 | 3.1 kW (cores 1.75 kW) | 91 / 0.71 kW | 50 / 0.39 kW |
| ferrite + 2 cm2 Cu2O (over rating) | 2.304 uWb | 95 | 24/4/6 | 37.7 | 87 uJ | 3 | 1639 | 12.8 kW (cores 7.6 kW) | 380 / 3.0 kW | 203 / 1.6 kW |

Winding: orthonol 127,267 turns (about 1.0 km at 8 mm per turn); ferrite 610,253 turns (4.9 km). Clock strings 208 m / 288 m of extra wire.

Reading: the Orthonol profile is the only one inside the assumed disc rating, and it costs about 3.1 kW at the rail with series resistors (CPU alone; plus 0.7 kW address decode and 0.4 kW read-out), 399 strings, and 1 km of winding. About 40 percent of that is core work, the rest is resistor loss, which the sine drive would cut (not re-sized for these strings: 13-core strings at 4.4 At, 0.4 A, are in the range where it should work, but it is untested). The ferrite profile is not practical with resistor drive (1,639 strings, 13 kW) and is over rating besides. Not yet done: analog run of the Orthonol profile through netlist_sim (needs its own loop R, L from matrix.csv), and cooling.


## Orthonol profile in the whole-CPU analog run (2026-12-30)

`netlist_sim/run_orthonol.sh` and `NS_ACUOX=<area cm2>` (new in `analog.rs`: Cu2O disc diode, knee 0.43 V, 1.1 ohm.cm2, reverse 11,000 ohm.cm2 per cm2, in place of the silicon stack). Orthonol core as in the matrix row (threshold 0.312 At = KF 1.486, Gs 1.075 = KGS 2.12, flux 4.608 uWb, turns 12/2/3, one 2 cm2 disc per loop, loop 70 uH and 2.7 ohm, split inhibit loops). K1, one sampled tick (tick 100), dt 0.1 us. The sample is small: one tick per run.

| clock | phase | corner | wrong reads | weakest ONE (inhibit / OR / delay) | loop peak |
|---|---|---|---|---|---|
| 4.37 At (39 units, the matrix value) | 28 us and 56 us | slow | 41 (12 inhibit, 4 OR, 25 delay) | 0.00 | 0.29 A |
| same, silicon 1 or 5 diodes instead of Cu2O | 28 us | slow | 41 | 0.00 | 0.28-0.29 A |
| same, demo core instead of Orthonol | 28 us | slow | 0 | 0.59 inhibit | 0.30 A |
| 5.4 At (48 units) | 28 us | slow | 38 | 0.26 | 0.37 A |
| 5.85 At (52) | 28 us | slow | 11 | 0.47 | 0.40 A |
| **6.3 At (56)** | 28 us | slow | 0 | 0.66 / 1.00 / 1.00 | 0.44 A |
| 6.3 At | 28 us | fast | 0 | 1.00 | 0.56 A |
| 6.3 At | 28 us | random 1, 2 | 0, 0 | 0.82, 0.67 | 0.56 A |
| 6.75 At (60) | 28 us | slow | 0 | 0.80 / 1.00 / 1.00 | 0.47 A |

Findings:
* **The matrix's clock of 4.37 At does not carry the CPU in this model**; the failure is the same with silicon diodes, so it comes from the core and clock, not the disc. The matrix rung test and the whole-CPU model disagree on this core (different switching law); the whole-CPU model is the stricter one (all inhibit, OR and delay cores read together, fan-out, spreads).
* At about 6.3 At (16 clock turns at 0.4 A) the logic is right at slow, fast and two random corners, but the loop peak is 0.44 to 0.56 A, **over the 0.4 A rating assumed for a 2 cm2 disc**; at 5.85 At the peak is 0.40 A and 11 reads fail. There is no window inside the assumed rating on this sample. A 3 or 4 cm2 disc would reopen it (and costs capacitance).
* The 56 us phase of the matrix row makes no difference to correctness here (same failures at 28 and 56 us), but it would halve the instruction rate (about 130 instr/s instead of 250); 28 us suffices.
* Cost at 6.3 At: 29 uJ per flip, about 2.5 kW for the CPU cores at the 56 us cycle, 16 clock turns, about 9 cores per series-resistor string (about 570 CPU strings, 4.5 kW from the rail with resistors). The sine drive has not been sized for this and must be.


### Larger disc (3 and 4 cm2), 2026-12-30

Same run (slow corner, 28 us, one tick, `NS_ACUOX=3|4`): at 48 units (5.4 At) 38 wrong reads, loop peak 0.369 A (same as 2 cm2); at 56 units (6.3 At) 0 wrong, weakest ONE 0.55-0.61 (inhibit), loop peak 0.435 A (2 cm2: 0.435 A). **The loop current is set by the core, clock and loop L and R, not by the disc, so a larger disc does not change the current; it raises the rating** (assumed 0.2 A/cm2: 0.6 A at 3 cm2, 0.8 A at 4 cm2, against peaks of 0.44 slow and 0.56 fast/random). With 3 to 4 cm2 the Orthonol design at 6.3 At is inside the assumed rating (3 cm2 with 7 percent margin at the fast corner, 4 cm2 with 30 percent). Caveats: the analog model does not scale the disc capacitance with area (a 4 cm2 disc is about 80 nF, which loads the loop and the clock: not modelled); the rating itself is still an assumption (Cu2O experiment); fast and random corners were run only at 2 cm2.


### Larger disc with the real disc capacitance, and the updated Orthonol profile (2026-12-30)

The analog model had given the Cu2O disc about 4 pF; it now uses 0.02 uF per cm2 (`NS_ACUOX`, 80 nF at 4 cm2). Runs (K1, one sampled tick, 28 us phase, clock 56 units = 6.3 At, Orthonol core as above):

| disc | corner | wrong reads | weakest ONE (NOT / inhibit) | loop peak | rating at 0.2 A/cm2 |
|---|---|---|---|---|---|
| 2 cm2 | slow | 0 | 0.87 / 0.64 | 0.448 A | 0.4 A: over |
| 3 cm2 | fast | 0 | 1.00 / 1.00 | 0.577 A | 0.6 A: 4 percent margin |
| **4 cm2** | slow | 0 | 0.87 / 0.52 | 0.445 A | 0.8 A |
| **4 cm2** | fast | 0 | 1.00 / 1.00 | 0.578 A | 0.8 A: 28 percent margin |
| 4 cm2 | random 1, 2 | 0, 0 | 0.80, 0.78 / 0.73, 0.61 | 0.565, 0.559 A | 0.8 A |

The disc capacitance did not change the result. **Orthonol + one 4 cm2 Cu2O disc per loop, clock 6.3 At, passes all four corners inside the assumed rating** (one sampled tick; weakest inhibit ONE 0.52 at the slow corner is the thin spot).

`gen_cpu.py PROFILE=orthonol` now means this design (16 clock turns, 6.3 At, 1 disc per loop). CPU: 5,114 loops = 5,114 discs; 151,632 turns (1.2 km winding wire); strings of at most 8 cores, 635 strings, 4.9 kW from the rail with series resistors (cores 2.5 kW); memsel 144 strings (1.1 kW), memout 78 strings (0.6 kW): **about 6.6 kW from the rail for the clocked logic with resistor drive.** **Oxide area: 4 cm2 x about 7,100 logic loops (CPU 5,114, memsel 1,357, memout 600) = about 2.8 m2 of copper oxide for the loops alone** (the ROM select discs are separate); this is now the main manufacturing cost of the profile, against 35,355 smaller diodes before. The sine drive for 8-core strings of 16 turns is not sized yet.


### Disc capacitance 0.2 uF/cm2 (barrier of tens of nanometres, Kuznetsov 1960), 2026-12-31

Same Orthonol design (6.3 At, 4 cm2 disc, 28 us phase, one K1 tick): with 0.2 uF/cm2 (0.8 uF per disc) instead of 0.02 uF/cm2 the design **fails**:
| corner | wrong reads | weakest ONE (inhibit / OR) | loop peak |
|---|---|---|---|
| slow | 13 (11 inhibit, 2 OR) | 0.43 / 0.47 | 0.435 A |
| fast | 2 (inhibit) | 0.97 | 0.563 A |
| random 1 | 0 | 0.64 / 0.78 | 0.556 A |
| random 2 | 1 (OR) | 0.52 / 0.42 | 0.556 A |
At 0.02 uF/cm2 all four corners had 0 wrong reads. So the Orthonol 4 cm2 result depends on the disc capacitance, and the barrier thickness (30 nm against 0.34 um) is the quantity that decides it. A thinner barrier needs a different design point (a larger clock, a smaller disc, or both; the smaller disc is over the rating), not yet searched. **Priority for the Cu2O experiment: measure the capacitance per cm2.**
