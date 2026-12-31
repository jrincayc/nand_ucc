# Which core and diode: what each matrix design costs the whole machine (2026-12-30)

Question: the CPU CAD's "book" profile (core 0.32 uWb, turns 29/31/6/8) needs a loop rectifier that drops about 0.24 V at 0.15 A (the whole-CPU analog run with the sine clock, CLOCK.md). Is there one? **No diode in the matrix gives that, and the book profile is not what the material matrix validated.** The matrix (MATERIAL_MATRIX.md) searched cores of flux 2.3 uWb and up (z = 0.5, 1, 2 times 4.6 uWb), not 0.32 uWb. The designs that work all have the 5 to 100 times more flux, and the cost of that flux is clock energy: every core flip takes (clock mmf x flux) from the clock string.

`material_matrix/core_profiles.py` turns `results/matrix.csv` into this table (clock energy E = clock At x flux; machine power = E x 6,899 clocked cores / 56 us, all flipping once per cycle; cores per series-resistor string = floor(0.8 x 9 us x 92 V / (N0 x flux)) at a 100 V rail). Galena rows left out; the table is sorted by E.

| core | diode | status | z | turns N0/N1/N2/Ni | clock At | flux uWb | E per flip uJ | machine kW | cores per string at 100 V | loop A (rating) |
|---|---|---|---|---|---|---|---|---|---|---|
| 50-50 NiFe (Orthonol) 12.7um | Germanium point-contact 1N34A (later (Ge/Si)) | WORKS | 0.5 | 9/96/16/24 | 3.4 | 2.304 | 8 | 1.0 | 31 | 0.037 (0.2) |
| 2714A | Germanium point-contact 1N34A (later (Ge/Si)) | WORKS | 0.5 | 10/24/4/6 | 3.8 | 2.304 | 9 | 1.1 | 28 | 0.167 (0.2) |
| Mo-permalloy 4-79 | Germanium point-contact 1N34A (later (Ge/Si)) | WORKS | 0.5 | 10/24/4/6 | 3.8 | 2.304 | 9 | 1.1 | 28 | 0.167 (0.2) |
| 50-50 NiFe (Orthonol) 12.7um | Cu2O disc 0.2 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 19/24/4/6 | 7.5 | 2.304 | 17 | 2.1 | 15 | 0.330 (0.04) |
| 50-50 NiFe (Orthonol) 12.7um | Silicon 1N4148 (later (Ge/Si)) | WORKS | 1 | 11/96/16/24 | 4.4 | 4.608 | 20 | 2.5 | 13 | 0.048 (0.45) |
| 50-50 NiFe (Orthonol) 12.7um | Cu2O disc 2 cm2 (1890 (Cu2O)) | WORKS | 1 | 11/12/2/3 | 4.4 | 4.608 | 20 | 2.5 | 13 | 0.387 (0.4) |
| 3.5% Si-Fe (Magnesil) 12um | Cu2O disc 0.2 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 23/48/8/12 | 9.0 | 2.304 | 21 | 2.6 | 12 | 0.197 (0.04) |
| 2714A | Silicon 1N4148 (later (Ge/Si)) | WORKS | 0.5 | 24/24/4/6 | 9.2 | 2.304 | 21 | 2.6 | 11 | 0.231 (0.45) |
| 2714A | Cu2O disc 0.2 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 24/24/4/6 | 9.2 | 2.304 | 21 | 2.6 | 11 | 0.228 (0.04) |
| Mo-permalloy 4-79 | Silicon 1N4148 (later (Ge/Si)) | WORKS | 0.5 | 24/24/4/6 | 9.2 | 2.304 | 21 | 2.6 | 11 | 0.231 (0.45) |
| Mo-permalloy 4-79 | Cu2O disc 0.2 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 24/24/4/6 | 9.2 | 2.304 | 21 | 2.6 | 11 | 0.228 (0.04) |
| 2714A | Germanium junction (book fig A.9) (later (Ge/Si)) | WORKS | 1 | 13/12/2/3 | 5.0 | 4.608 | 23 | 2.9 | 11 | 0.450 (1) |
| Mo-permalloy 4-79 | Germanium junction (book fig A.9) (later (Ge/Si)) | WORKS | 1 | 13/12/2/3 | 5.0 | 4.608 | 23 | 2.9 | 11 | 0.450 (1) |
| 50-50 NiFe (Orthonol) 12.7um | Germanium junction (book fig A.9) (later (Ge/Si)) | WORKS | 1 | 15/12/2/3 | 5.6 | 4.608 | 26 | 3.2 | 9 | 0.495 (1) |
| 2714A | Cu2O disc 0.65 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 32/12/2/3 | 12.6 | 2.304 | 29 | 3.6 | 8 | 0.473 (0.13) |
| Mo-permalloy 4-79 | Cu2O disc 0.65 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 32/12/2/3 | 12.6 | 2.304 | 29 | 3.6 | 8 | 0.473 (0.13) |
| 2714A | Cu2O disc 2 cm2 (1890 (Cu2O)) | MARGINAL | 0.5 | 32/12/2/3 | 12.6 | 2.304 | 29 | 3.6 | 8 | 0.485 (0.4) |
| Mo-permalloy 4-79 | Cu2O disc 2 cm2 (1890 (Cu2O)) | MARGINAL | 0.5 | 32/12/2/3 | 12.6 | 2.304 | 29 | 3.6 | 8 | 0.485 (0.4) |
| 3.5% Si-Fe (Magnesil) 12um | Germanium junction (book fig A.9) (later (Ge/Si)) | WORKS | 0.5 | 37/24/4/6 | 14.8 | 2.304 | 34 | 4.2 | 7 | 0.655 (1) |
| 3.5% Si-Fe (Magnesil) 12um | Cu2O disc 0.65 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 37/24/4/6 | 14.8 | 2.304 | 34 | 4.2 | 7 | 0.658 (0.13) |
| Iron foil 12um (best case annealed electrolytic) | Silicon 1N4148 (later (Ge/Si)) | WORKS OVER RATING | 0.5 | 38/24/4/6 | 15.1 | 2.304 | 35 | 4.3 | 7 | 0.667 (0.45) |
| 50-50 NiFe (Orthonol) 12.7um | Cu2O disc 0.65 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 1 | 25/12/2/3 | 10.0 | 4.608 | 46 | 5.7 | 5 | 0.817 (0.13) |
| Mn-Mg-Zn ferrite (NASA 1967) | Germanium junction (book fig A.9) (later (Ge/Si)) | WORKS | 0.5 | 55/24/4/6 | 21.9 | 2.304 | 51 | 6.2 | 5 | 0.965 (1) |
| Mn-Mg-Zn ferrite (NASA 1967) | Cu2O disc 0.2 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 55/48/8/12 | 21.9 | 2.304 | 51 | 6.2 | 5 | 0.485 (0.04) |
| Mn-Mg-Zn ferrite (NASA 1967) | Cu2O disc 2 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 71/24/4/6 | 28.2 | 2.304 | 65 | 8.0 | 4 | 1.266 (0.4) |
| Mg-Mn ferrite (memory core) | Cu2O disc 0.65 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 75/24/4/6 | 29.6 | 2.304 | 68 | 8.4 | 3 | 1.343 (0.13) |
| Mg-Mn ferrite (memory core) | Cu2O disc 0.2 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 95/48/8/12 | 37.7 | 2.304 | 87 | 10.7 | 3 | 0.829 (0.04) |
| Mg-Mn ferrite (memory core) | Cu2O disc 2 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 0.5 | 95/24/4/6 | 37.7 | 2.304 | 87 | 10.7 | 3 | 1.673 (0.4) |
| 3.5% Si-Fe (Magnesil) 12um | Silicon 1N4148 (later (Ge/Si)) | WORKS OVER RATING | 2 | 29/12/2/3 | 11.5 | 9.216 | 106 | 13.0 | 2 | 1.009 (0.45) |
| 3.5% Si-Fe (Magnesil) 12um | Cu2O disc 2 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 2 | 29/12/2/3 | 11.5 | 9.216 | 106 | 13.0 | 2 | 1.023 (0.4) |
| Mn-Mg-Zn ferrite (NASA 1967) | Cu2O disc 0.65 cm2 (1890 (Cu2O)) | WORKS OVER RATING | 1 | 78/24/4/6 | 31.0 | 4.608 | 143 | 17.6 | 1 | 1.374 (0.13) |
| Mn-Mg-Zn ferrite (NASA 1967) | Silicon 1N4148 (later (Ge/Si)) | WORKS OVER RATING | 1 | 100/24/4/6 | 39.9 | 4.608 | 184 | 22.6 | 1 | 1.774 (0.45) |
| Mg-Mn ferrite (memory core) | Silicon 1N4148 (later (Ge/Si)) | WORKS OVER RATING | 1 | 105/24/4/6 | 41.9 | 4.608 | 193 | 23.8 | 1 | 1.822 (0.45) |
| Mg-Mn ferrite (memory core) | Germanium junction (book fig A.9) (later (Ge/Si)) | WORKS OVER RATING | 1 | 105/24/4/6 | 41.9 | 4.608 | 193 | 23.8 | 1 | 1.822 (1) |
| 3.5% Si-Fe (Magnesil) 12um | Germanium point-contact 1N34A (later (Ge/Si)) | WORKS OVER RATING | 2 | 173/24/4/6 | 68.9 | 9.216 | 635 | 78.3 | 1 | 0.913 (0.2) |

reference: the 'book' profile of the CPU CAD: flux 0.32 uWb, clock 5.1 At, 29 turns: E = 1.6 uJ, 0.20 kW, 70 cores per string (not in the matrix: the matrix has no core below flux 2.3 uWb).

## Reading
* **Every design the matrix supports needs about 1 to 24 kW of clock power for the clocked cores (CPU, address decode, read-out), 5 to 100 times the 0.2 kW of the book profile**; the energy-recovering sine drive (CLOCK.md) would recover most of the resistor loss but not the core energy itself. 1 kW or more in about 0.1 m3 of cores is a cooling problem the CAD has not addressed (the plates are 14 mm apart, open on the sides).
* **Strings get short:** 3 to 15 cores per series string for the ferrite and Cu2O designs (resistor drive). The CPU's 4,873 cores need 330 to 1,600 strings instead of 87; a sine bus has the same volt-second limit (volts per string = cores x N0 x flux / 8 us), so ferrite cores want turns reduced and current raised (N0 of 1 to 3 at 20 to 40 A) or many more drivers. Not designed.
* **The 1890-material rows** (Cu2O discs; stock iron has no working design, MATERIAL_MATRIX.md): Orthonol tape (not an 1890 material, CORES.md) or Si-Fe tape with 0.2 to 2 cm2 Cu2O discs at 17 to 106 uJ per flip, and the ferrites (fired oxides, buildable from 1890 materials in principle) at 51 to 143 uJ. Only one row with Cu2O is inside the assumed disc rating: **Orthonol, 2 cm2 Cu2O disc, z = 1: 11 turns clock, 12/2/3 signal turns, 4.4 At clock, 20 uJ per flip, 2.5 kW, 13 cores per string, loop peak 0.39 A against 0.4 A assumed rating.** Everything else is over the rating, which the Cu2O experiment (EXPERIMENT_COPPER_OXIDE.md) has to settle.
* **Therefore the CPU CAD's book profile is optimistic by a factor 10 or more in power and string length.** The tables of gen_cpu.py are valid as counts of cores, loops, diodes, plates and as the wiring; turns, winding wire, string lengths and power change with the profile. Next: give gen_cpu.py a profile for the Orthonol + 2 cm2 Cu2O row (and one ferrite row) and regenerate; decide whether the machine is 2.5 kW of clock power plus cooling, or the cores must get smaller flux with a low-drop rectifier (a point-contact or Schottky-type diode with 0.25 V at 0.15 A; not an 1890 part).
* Limits: E = F x flux is an upper bound (the string carries the full clock mmf while the core flips; a sine drive with chokes delivers about the real work); matrix designs are corner and 12-build searches of rung 0 and 1 only, not whole-CPU runs; the 0.32 uWb "book" core was never searched in the matrix at all.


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
