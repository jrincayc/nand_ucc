# Material matrix: rung 0 and rung 1 for every core material and diode type

Status 2026-12-29. Question (Joshua): which combinations of diode type (silicon, germanium, Cu2O, galena) and core material
(Metglas 2714A, memory-core ferrite, stock 1890s iron, ...) give working logic for the two smallest demo circuits, rung 0
(Y = (A and not B) or C: inhibit, delay, OR, delay, 7 cores) and rung 1 (one register bit, 5 cores with a recirculating loop)?
Everything here is simulation. Nothing has been measured; the numbers that decide the result are the **parameters in the
tables below**, and they are in two CSV files (`params/cores.csv`, `params/diodes.csv`) so that measured values can be put in
and the matrix re-run (`run_matrix.sh`, see "Re-running").

Files (all in `world_1890_computer/material_matrix/`): `src/main.rs` (simulator, dependency-free Rust), `params/*.csv`,
`results/matrix.csv` (every pair, with the design found), `results/run*/` (raw runs), `schematics/` (SVG and wiring list of
rung 0 and rung 1 for every pair with a design, `INDEX.md` lists them and the pairs with "None found"), `draw_schematics.py`,
`make_tables.py`, `merge.py`.

**Safety and scope.** Galena (PbS) is a lead compound. It is in the matrix as a simulation-only parameter set; this project gives no contact, handling or build guidance for it, and its schematics are only the same circuit diagrams as for the other diodes. Experiments with lead compounds are not proposed. Cu2O dust is toxic when inhaled (experiments/SAFETY.md).

## What was simulated

* **Circuits.** The demo's rung 0 and rung 1 exactly as in `demo/schematics.py`: inhibit/OR/delay cores, one loop per sender
  (up to two receivers per loop, one loop per inhibit winding), a probe tap on the output core, two clock strings (A reads
  even-level cores, B odd-level), ideal current-pulse clock, 14 us phase (56 us where needed). Input cores are set directly
  (the write circuit is not part of this matrix; the table of designs gives the write turns that would be needed).
* **Solver.** The core/loop solver of `sim/src/net.rs` (square-loop cores with a reversible part, diode loops solved together
  every 0.05 us; 0.1 us while screening), copied into the new crate so that it stands alone. With the demo's own parts
  (2714A-class core as the demo assumes, 5 x 1N4148, clock 3.83 At) it gives the same result as `sdloop rung1`
  (`material_matrix --check`).
* **Tests per design.** Rung 0: 16 words (all eight input states forward and backward) on the slow corner and on the fast corner,
  then 40 random words on each random build; Y is read three phases after the inputs; a word is right if Y is on the correct
  side of 0.5 and (worst ONE - worst ZERO) > 0.5 over the run. Rung 1: 40 cycles (screen) or 100 cycles (random builds) of load 1,
  hold, load 0, hold, random operations; Q is checked after every cycle.
* **Spreads.** The book's spreads for every core and loop (flux +-7.8 %, F0 +-4.8 %, Gs +-7.4 %, drive +-11.1 %, diode drop +-15 %,
  loop R +-43 %, L +-15 %); slow corner, fast corner (noise threshold 0.15/0.21 of F0, 1 us rise), and 12 random builds at book spreads.
  The same relative spreads are used for every material; real spreads of iron or ferrite are probably larger.
* **What "works" means.** *WORKS*: one design passes both rungs on both corners and on all 12 random builds of both rungs (11 of 12
  is shown as such) and its largest loop current stays within the diode's rating. *works, over rating*: the same, but the
  largest simulated loop current exceeds the (assumed) repetitive-current rating of the diode. *marginal*: both rungs pass
  both corners but fewer than 11 of 12 random builds pass (or only a corner screen was done). *rung 0 only*: only rung 0 passes.
  *None found*: no design in the searched space passes rung 0 on both corners.
* **Searched space (per core/diode pair).** Core size factor z = 0.5, 1, 2 (flux 4.608 uWb x z, path x sqrt(z), never below
  16 mm); turn scale s = 1, 2, 4, 8, 16 (N1, N2, Ni = 12 s, 2 s, 3 s; loop R and L x s^2, which keeps loop current x 1/s and
  voltage x s); 1, 2, 3 or 5 diodes in series per loop; clock mmf 8 to 84 times the core's F0 (nine steps); clock phase 14 or 56 us;
  for the six cores whose F0 or Gs is above the demo core's also loop L and R matched to the core energy (see below). About 300
  to 1,200 clock settings are screened per pair; the middle of the passing clock window is then tested on 12 random builds, and up
  to six such designs are tried. This is a search, not a proof: "None found" means nothing was found in this space.
* **Energy-matched loop L.** The demo's L = 70 uH and R = 2.8 ohm are right for the demo core. A core with ten times the
  threshold stores ten times the energy per switch, and with L = 70 uH the loop inductance alone holds as much energy as the
  sender: the sender dumps its flux in 1 us and the loop current never reaches F0/N2 (seen with the ferrite cores).
  For those cores L and R are scaled by kappa = (0.21 At / F0) x (flux / 4.608 uWb).

### Core parameters

| core | Bs (T) | F0 (A/m) | Sw used (A/m.us) | S | rho (uOhm.cm) | t (um) | reference core: section (mm2), path (mm), F0 (At), Gs (At.us) |
|---|---|---|---|---|---|---|---|
| 2714A | 0.57 | 13.125 | 31.7 | 0.9 | 142 | 20 | 4.0, 16.0, 0.210, 0.508 |
| Mo-permalloy 4-79 | 0.7 | 13.125 | 31.7 | 0.9 | 57 | 6.35 | 3.3, 16.0, 0.210, 0.508 |
| 50-50 NiFe (Orthonol) 12.7um | 1.5 | 19.5 | 67.2 | 0.9 | 45 | 12.7 | 1.5, 16.0, 0.312, 1.075 |
| 3.5% Si-Fe (Magnesil) 12um | 1.8 | 51.3 | 64.8 | 0.9 | 50 | 12 | 1.3, 16.0, 0.821, 1.037 |
| Mn-Mg-Zn ferrite (NASA 1967) | 0.106 | 60.5 | 39.8 | 0.95 | 0 | 0 | 21.7, 36.6, 2.214, 1.457 |
| Mg-Mn ferrite (memory core) | 0.22 | 150 | 63.7 | 0.95 | 0 | 0 | 10.5, 25.4, 3.811, 1.618 |
| Stock iron 50um (annealed wrought iron) | 2.15 | 123.5 | 6926.5 | 0.6 | 9.7 | 50 | 1.1, 16.0, 1.976, 110.825 |
| Iron foil 12um (best case annealed electrolytic) | 2.15 | 29.5 | 399.0 | 0.75 | 9.7 | 12 | 1.1, 16.0, 0.472, 6.384 |

Basis of each row:

* **2714A**: DEMO ASSUMPTION: F0 and Gs of the book Mo-permalloy core (0.21 At and 0.5075 At.us on 16 mm) as used by the demo; Bs rho from the Metglas bulletin (CORES.md); thickness 20 um is a recollection; not measured for 2714A
* **Mo-permalloy 4-79**: Book core values (Meyerhoff table A.1: F0 0.21 At and Gs 0.5075 At.us on 16 mm; 1/4 mil tape); flux scaled to the demo 4.608 uWb by a larger core
* **50-50 NiFe (Orthonol) 12.7um**: F0 = book 13.1 + (DC Hc 0.1 Oe = 8 A/m minus book DC 1.6 A/m) (CORES.md table); Sw = eddy estimate; squareness assumed
* **3.5% Si-Fe (Magnesil) 12um**: F0 = book 13.1 + (DC Hc 0.5 Oe = 39.8 A/m minus 1.6) (CORES.md table); Sw eddy estimate; squareness assumed (grain-oriented can be high)
* **Mn-Mg-Zn ferrite (NASA 1967)**: NASA NTRS 19670006062 Table IV best composition: Hc 0.76 Oe; Sw 0.50 us.Oe; Br 1010 G; Br/Bm 0.95 (Bm = 1010/0.95 G); laminated-array ferrite
* **Mg-Mn ferrite (memory core)**: Patent US2877183: rectangular Mg-Mn ferrites have Hc about 1.5-3 At/cm (low end used); Sw 0.8 us.Oe and Bs 0.22 T are RECALLED typical values not verified
* **Stock iron 50um (annealed wrought iron)**: Hc 112 A/m for 99.8% ingot iron (arXiv 1103.1069 table) + 11.5 A/m dynamic excess; Bs 2.15 T; rho 9.71 uOhm.cm (NIST); thinnest stock sheet 50 um assumed; squareness ASSUMED (iron has no square loop)
* **Iron foil 12um (best case annealed electrolytic)**: Electrolytic annealed iron Hc 18 A/m (arXiv 1103.1069) + 11.5; 12 um foil is an OPTIMISTIC assumption (rolled or electrodeposited foil); squareness ASSUMED

### Diode parameters

| diode | model | parameters | reverse | capacitance | rating (A) |
|---|---|---|---|---|---|
| Ideal diode (control) | ideal | no forward drop (1 mohm) | 1e+09 ohm | none | 0 |
| Silicon 1N4148 | shockley | n 1.752, Is 2.52e-9 A, Rs 0.568 ohm | 1e+07 ohm per diode | 4 pF per diode | 0.45 |
| Germanium junction (book fig A.9) | bookge | book table: 0.31 V at 1 mA, 0.45 at 10 mA, 0.58 at 37 mA, 0.75 at 83 mA, 0.92 at 165 mA, 1.3 at 0.5 A, 1.6 at 1 A | 1e+07 ohm per diode | 0 pF | 1.0 |
| Germanium point-contact 1N34A | shockley | n 1.5, Is 5e-7 A, Rs 15 ohm | 300000 ohm per diode | 1 pF per diode | 0.2 |
| Cu2O disc 0.2 cm2 | cuox | vk 0.43 V, 1.1 ohm.cm2 slope, area 0.2 cm2 | 11000 ohm.cm2 (= 55000 ohm) | 0.02 uF/cm2 (= 4.0 nF) | 0.04 |
| Cu2O disc 0.65 cm2 | cuox | vk 0.43 V, 1.1 ohm.cm2 slope, area 0.65 cm2 | 11000 ohm.cm2 (= 16923 ohm) | 0.02 uF/cm2 (= 13.0 nF) | 0.13 |
| Cu2O disc 2 cm2 | cuox | vk 0.43 V, 1.1 ohm.cm2 slope, area 2.0 cm2 | 11000 ohm.cm2 (= 5500 ohm) | 0.02 uF/cm2 (= 40.0 nF) | 0.4 |
| Galena point contact (SIMULATION ONLY) | shockley | n 2, Is 5e-5 A, Rs 40 ohm | 10000 ohm per diode | 1 pF per diode | 0.02 |

Basis of each row:

* **Ideal diode (control)**: Control: no forward drop or leakage; shows what the core alone allows
* **Silicon 1N4148**: SPICE model used by the demo (IS 2.52 nA; N 1.752; RS 0.568 ohm; CJ 4 pF); 0.45 A repetitive rating as recalled in CORES.md (check the datasheet)
* **Germanium junction (book fig A.9)**: Table read from Meyerhoff fig. A.9 (0.31 V at 1 mA to 1.6 V at 1 A); no leakage or capacitance in the source; 1 A rating is the top of the plotted curve
* **Germanium point-contact 1N34A**: Fitted loosely to 1N34A datasheets: VF max 1 V at 5 mA; IR 30 uA at 10 V; Cj 1 pF; IFSR repetitive 200 mA; typical curve not available (fit is a guess within those limits)
* **Cu2O disc 0.2 cm2**: Project fit (MODEL.md/RECTIFIERS.md: Sams 1957 and NBS); rating 0.2 A/cm2 is the continuous-use figure scaled (pulse rating unknown)
* **Cu2O disc 0.65 cm2**: As above for a 0.65 cm2 disc (the project nominal)
* **Cu2O disc 2 cm2**: As above for a 2 cm2 disc: large enough that the loop current stays within the continuous rating scaled from 0.2 A/cm2 (capacitance 40 nF)
* **Galena point contact (SIMULATION ONLY)**: ASSUMED: no measured data found. Forward about 0.2 V at 1 mA and 0.7 V at 10 mA; reverse 10 kohm; rating 20 mA is a guess (contact fuses). Lead compound: no build guidance is given anywhere in this project

## Results

### Result matrix (rows: core, columns: diode)

| core | Ideal diode (control) | Silicon 1N4148 | Germanium junction (book fig A.9) | Germanium point-contact 1N34A | Cu2O disc 0.2 cm2 | Cu2O disc 0.65 cm2 | Cu2O disc 2 cm2 | Galena point contact (sim only) |
|---|---|---|---|---|---|---|---|---|
| 2714A | None found | WORKS | WORKS | WORKS | works, over rating (11/12 builds) | works, over rating (11/12 builds) | marginal | works, over rating |
| Mo-permalloy 4-79 | None found | WORKS | WORKS | WORKS | works, over rating (11/12 builds) | works, over rating (11/12 builds) | marginal | works, over rating |
| 50-50 NiFe (Orthonol) 12.7um | None found | WORKS (11/12 builds) | WORKS (11/12 builds) | WORKS | works, over rating | works, over rating | WORKS | rung 0 only (corners) |
| 3.5% Si-Fe (Magnesil) 12um | None found | works, over rating (11/12 builds) | WORKS | works, over rating | works, over rating | works, over rating | works, over rating | works, over rating |
| Mn-Mg-Zn ferrite (NASA 1967) | None found | works, over rating (11/12 builds) | WORKS (11/12 builds) | rung 0 only (corners) | works, over rating | works, over rating | works, over rating | rung 0 only (corners) |
| Mg-Mn ferrite (memory core) | None found | works, over rating (11/12 builds) | works, over rating (11/12 builds) | rung 0 only (corners) | works, over rating | works, over rating (11/12 builds) | works, over rating | rung 0 only (corners) |
| Stock iron 50um (annealed wrought iron) | None found | None found | None found | None found | None found | None found | None found | None found |
| Iron foil 12um (best case annealed electrolytic) | None found | works, over rating | rung 0 only (corners) | rung 0 only (corners) | None found | None found | None found | None found |

## Findings

* **Demo parts confirmed.** 2714A (or the book Mo-permalloy) with silicon, germanium junction or 1N34A diodes: both rungs pass every random build, in designs with the demo's turns (or 2x turns with a half-size core), and within the diode rating for silicon and germanium.
* **Zero-drop diode fails with every core.** The logic needs the forward drop to block ZERO noise; the control row shows it is a requirement, not a nuisance.
* **Cu2O works only above my assumed current rating** (0.2 A/cm2 scaled; pulse rating unknown), except Orthonol with the 2 cm2 disc. Typical builds need 0.2 to 0.5 A in the loops, so disc area (about 2 cm2 or more) and its pulse rating are the open question, not logic margin. 11 of 12 builds is the usual outcome for rung 1 with small discs.
* **Ferrite works in simulation only after the loop inductance is matched to the core energy.** With the demo's 70 uH x s^2 both ferrites showed "None found"; with energy-matched L and R they work with silicon, germanium junction and Cu2O, mostly above the diode rating (large threshold means large loop current or many turns). They need big cores (NASA ferrite about 22 mm2 section, path 37 mm) and the threshold values are literature numbers I could not check against pulse data.
* **Si-Fe and Orthonol** (12 um tape) work, again mostly over rating; both rely on tape that CORES.md already flags as hard to make.
* **Stock iron (50 um): None found with every diode.** Eddy-current switching constant about 6,900 A/m.us (200x the book core) and squareness 0.6. Even best-case 12 um iron foil gives only one marginal pass (silicon, over rating) and rung-0-only results.
* **Galena** (assumed parameters, rating 20 mA) works in simulation only with 96 turns on the output winding (about 0.06 A, three times its assumed rating) and a 56 us phase. Treat it as: not practical, and the parameters are guesses.
* **"None found" is limited to the searched space** (see method); the ferrite case shows an unsearched variable (loop L) can flip a cell.

### Best design found for each pair that is not "None found"

| core | diode | status | diodes per loop | N1/N2/Ni | loop L (uH), Rt (ohm) | clock (At) | N0 at 0.4 A | core size z, phase (us) | R0 / R1 builds ok | worst ONE, ZERO (R0 / R1) | peak loop A (rating) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2714A | Silicon 1N4148 | WORKS | 5 | 24/4/6 | 280, 10.8 | 9.240 | 24 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.06 | 0.231 (0.45) |
| 2714A | Germanium junction (book fig A.9) | WORKS | 5 | 12/2/3 | 70, 2.7 | 5.040 | 13 | 1, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 0.450 (1) |
| 2714A | Germanium point-contact 1N34A | WORKS | 1 | 24/4/6 | 280, 10.8 | 3.780 | 10 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.73, 0.12 | 0.167 (0.2) |
| 2714A | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 280, 10.8 | 9.240 | 24 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.01 / 0.82, 1.00 | 0.228 (0.04) |
| 2714A | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 3 | 12/2/3 | 70, 2.7 | 12.600 | 32 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.01 / 0.66, 1.00 | 0.473 (0.13) |
| 2714A | Galena point contact (SIMULATION ONLY) | WORKS OVER RATING | 5 | 96/16/24 | 4480, 172.8 | 12.600 | 32 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.62, 0.24 | 0.061 (0.02) |
| Mo-permalloy 4-79 | Silicon 1N4148 | WORKS | 5 | 24/4/6 | 280, 10.8 | 9.240 | 24 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.06 | 0.231 (0.45) |
| Mo-permalloy 4-79 | Germanium junction (book fig A.9) | WORKS | 5 | 12/2/3 | 70, 2.7 | 5.040 | 13 | 1, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 0.450 (1) |
| Mo-permalloy 4-79 | Germanium point-contact 1N34A | WORKS | 1 | 24/4/6 | 280, 10.8 | 3.780 | 10 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.73, 0.12 | 0.167 (0.2) |
| Mo-permalloy 4-79 | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 280, 10.8 | 9.240 | 24 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.01 / 0.82, 1.00 | 0.228 (0.04) |
| Mo-permalloy 4-79 | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 3 | 12/2/3 | 70, 2.7 | 12.600 | 32 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.01 / 0.66, 1.00 | 0.473 (0.13) |
| Mo-permalloy 4-79 | Galena point contact (SIMULATION ONLY) | WORKS OVER RATING | 5 | 96/16/24 | 4480, 172.8 | 12.600 | 32 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.62, 0.24 | 0.061 (0.02) |
| 50-50 NiFe (Orthonol) 12.7um | Silicon 1N4148 | WORKS | 5 | 96/16/24 | 4480, 172.8 | 4.368 | 11 | 1, 56 | 12/12 , 11/12 | 1.00, 0.00 / 0.86, 1.00 | 0.048 (0.45) |
| 50-50 NiFe (Orthonol) 12.7um | Germanium junction (book fig A.9) | WORKS | 3 | 12/2/3 | 70, 2.7 | 5.616 | 15 | 1, 14 | 12/12 , 11/12 | 1.00, 0.00 / 0.94, 1.00 | 0.495 (1) |
| 50-50 NiFe (Orthonol) 12.7um | Germanium point-contact 1N34A | WORKS | 5 | 96/16/24 | 1508, 58.15 | 3.432 | 9 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.86, 0.21 | 0.037 (0.2) |
| 50-50 NiFe (Orthonol) 12.7um | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 94.23, 3.635 | 7.488 | 19 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.03 | 0.330 (0.04) |
| 50-50 NiFe (Orthonol) 12.7um | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 5 | 12/2/3 | 70, 2.7 | 9.984 | 25 | 1, 14 | 12/12 , 12/12 | 1.00, 0.02 / 1.00, 0.42 | 0.817 (0.13) |
| 50-50 NiFe (Orthonol) 12.7um | Galena point contact (SIMULATION ONLY) | R0 ONLY (corners) | 1 | 24/4/6 | 280, 10.8 | 13.728 | 35 | 1, 14 | corners only |  | 0.396 (0.02) |
| 3.5% Si-Fe (Magnesil) 12um | Silicon 1N4148 | WORKS OVER RATING | 5 | 12/2/3 | 70, 2.7 | 11.491 | 29 | 2, 14 | 12/12 , 11/12 | 1.00, 0.00 / 0.82, 1.00 | 1.009 (0.45) |
| 3.5% Si-Fe (Magnesil) 12um | Germanium junction (book fig A.9) | WORKS | 5 | 24/4/6 | 35.81, 1.381 | 14.774 | 37 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 0.655 (1) |
| 3.5% Si-Fe (Magnesil) 12um | Germanium point-contact 1N34A | WORKS OVER RATING | 5 | 24/4/6 | 280, 10.8 | 68.947 | 173 | 2, 14 | 12/12 , 12/12 | 1.00, 0.00 / 0.70, 0.21 | 0.913 (0.2) |
| 3.5% Si-Fe (Magnesil) 12um | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 48/8/12 | 143.2, 5.525 | 9.029 | 23 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.02 | 0.197 (0.04) |
| 3.5% Si-Fe (Magnesil) 12um | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 35.81, 1.381 | 14.774 | 37 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.02 | 0.658 (0.13) |
| 3.5% Si-Fe (Magnesil) 12um | Galena point contact (SIMULATION ONLY) | WORKS OVER RATING | 1 | 24/4/6 | 280, 10.8 | 49.248 | 124 | 2, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.65, 0.24 | 0.933 (0.02) |
| Mn-Mg-Zn ferrite (NASA 1967) | Silicon 1N4148 | WORKS OVER RATING | 5 | 24/4/6 | 26.56, 1.024 | 39.855 | 100 | 1, 14 | 12/12 , 11/12 | 1.00, 0.00 / 1.00, 1.00 | 1.774 (0.45) |
| Mn-Mg-Zn ferrite (NASA 1967) | Germanium junction (book fig A.9) | WORKS | 3 | 24/4/6 | 18.77, 0.7241 | 21.919 | 55 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.00 / 1.00, 1.00 | 0.965 (1) |
| Mn-Mg-Zn ferrite (NASA 1967) | Germanium point-contact 1N34A | R0 ONLY (corners) | 1 | 24/4/6 | 26.56, 1.024 | 70.854 | 178 | 1, 14 | corners only |  | 2.000 (0.2) |
| Mn-Mg-Zn ferrite (NASA 1967) | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 48/8/12 | 75.1, 2.897 | 21.919 | 55 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 0.485 (0.04) |
| Mn-Mg-Zn ferrite (NASA 1967) | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 26.56, 1.024 | 30.999 | 78 | 1, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 1.374 (0.13) |
| Mn-Mg-Zn ferrite (NASA 1967) | Galena point contact (SIMULATION ONLY) | R0 ONLY (corners) | 1 | 24/4/6 | 26.56, 1.024 | 132.851 | 333 | 1, 14 | corners only |  | 2.000 (0.02) |
| Mg-Mn ferrite (memory core) | Silicon 1N4148 | WORKS OVER RATING | 5 | 24/4/6 | 15.43, 0.5951 | 41.916 | 105 | 1, 14 | 12/12 , 11/12 | 1.00, 0.00 / 1.00, 1.00 | 1.822 (0.45) |
| Mg-Mn ferrite (memory core) | Germanium junction (book fig A.9) | WORKS OVER RATING | 5 | 24/4/6 | 15.43, 0.5951 | 41.916 | 105 | 1, 14 | 12/12 , 11/12 | 1.00, 0.00 / 1.00, 1.00 | 1.822 (1) |
| Mg-Mn ferrite (memory core) | Germanium point-contact 1N34A | R0 ONLY (corners) | 1 | 24/4/6 | 15.43, 0.5951 | 91.454 | 229 | 1, 14 | corners only |  | 2.000 (0.2) |
| Mg-Mn ferrite (memory core) | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 48/8/12 | 43.65, 1.684 | 37.723 | 95 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 0.94, 0.03 | 0.829 (0.04) |
| Mg-Mn ferrite (memory core) | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 2 | 24/4/6 | 10.91, 0.4209 | 29.639 | 75 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.00 / 0.63, 1.00 | 1.343 (0.13) |
| Mg-Mn ferrite (memory core) | Galena point contact (SIMULATION ONLY) | R0 ONLY (corners) | 1 | 48/8/12 | 61.72, 2.38 | 121.938 | 305 | 1, 14 | corners only |  | 2.000 (0.02) |
| Iron foil 12um (best case annealed electrolytic) | Silicon 1N4148 | WORKS OVER RATING | 3 | 24/4/6 | 62.29, 2.403 | 15.104 | 38 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.02 / 0.99, 0.09 | 0.667 (0.45) |
| Iron foil 12um (best case annealed electrolytic) | Germanium junction (book fig A.9) | R0 ONLY (corners) | 5 | 12/2/3 | 70, 2.7 | 28.320 | 71 | 2, 14 | corners only |  | 1.700 (1) |
| Iron foil 12um (best case annealed electrolytic) | Germanium point-contact 1N34A | R0 ONLY (corners) | 2 | 24/4/6 | 280, 10.8 | 15.104 | 38 | 2, 56 | corners only |  | 0.657 (0.2) |
| 2714A | Cu2O disc 2 cm2 | MARGINAL | 3 | 12/2/3 | 70, 2.7 | 12.600 | 32 | 0.5, 14 | 12/12 , 10/12 | 1.00, 0.00 / 0.62, 1.00 | 0.485 (0.4) |
| Mo-permalloy 4-79 | Cu2O disc 2 cm2 | MARGINAL | 3 | 12/2/3 | 70, 2.7 | 12.600 | 32 | 0.5, 14 | 12/12 , 10/12 | 1.00, 0.00 / 0.62, 1.00 | 0.485 (0.4) |
| 50-50 NiFe (Orthonol) 12.7um | Cu2O disc 2 cm2 | WORKS | 1 | 12/2/3 | 70, 2.7 | 4.368 | 11 | 1, 56 | 12/12 , 12/12 | 1.00, 0.01 / 0.97, 0.14 | 0.387 (0.4) |
| 3.5% Si-Fe (Magnesil) 12um | Cu2O disc 2 cm2 | WORKS OVER RATING | 5 | 12/2/3 | 70, 2.7 | 11.491 | 29 | 2, 56 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.05 | 1.023 (0.4) |
| Mn-Mg-Zn ferrite (NASA 1967) | Cu2O disc 2 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 18.77, 0.7241 | 28.182 | 71 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 1.266 (0.4) |
| Mg-Mn ferrite (memory core) | Cu2O disc 2 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 10.91, 0.4209 | 37.723 | 95 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 1.673 (0.4) |

## What is not in the matrix (limits)

* Parameters, not physics, decide most cells. Dynamic threshold F0 and switching constant Sw of every non-demo core are
  estimates from DC coercivity or datasheet values (basis in the core table). A measured F0 or Sw that is 2x off moves a cell.
* The same book spreads are used for all materials. Ferrite and thin iron foil are probably worse.
* Diode ratings are repetitive-current figures I recall or scaled (Cu2O: 0.2 A/cm2 continuous); pulse ratings (1 us pulses
  at 0.2 to 1 A) may be higher or lower. "Over rating" is a flag, not a measured failure.
* No clock driver compliance (volts), no winding resistance, leakage inductance or stray capacitance (large N1 = 96 to 192
  designs would have all three), no temperature, no ageing (Cu2O resistance rises about 10 % a year idle).
* The write circuit of the input cores and the sense chain are not simulated here.
* Rung 0 and rung 1 are small. Whole-CPU margins (netlist_sim/ANALOG.md) were only run for the demo parts.
* Single-core squareness S is one number; the loop shapes of iron and ferrite are not those of the book core.

## Re-running

```
cd material_matrix
cargo build --release
./target/release/material_matrix --list                    # parameters as the program reads them
./target/release/material_matrix --check                   # the demo parts: rung 0 and rung 1 pass on all builds
./target/release/material_matrix --only "ferrite | Silicon" --out /tmp/t   # one pair
MM_SCALES=8,16 MM_LRULE=1 ./target/release/material_matrix --cores params/cores_D.csv --out results/runD
python3 merge.py && python3 make_tables.py && python3 draw_schematics.py   # merge the runs, tables, schematics
```
Env: `MM_SCALES` (turn scales, default 1,2,4), `MM_LRULE=1` (energy-matched L and R), `MM_BUILDS` (12), `MM_THREADS` (2), `MM_VERBOSE`,
`MM_QUICK`. To try a measured part: edit its row in `params/cores.csv` or `params/diodes.csv` (or add a row) and run `--only "name"`.
The full matrix of 64 pairs takes about 3 hours on two cores in four runs (A, B, C, D, see `merge.py`).
