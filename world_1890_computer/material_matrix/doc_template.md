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

{{SAFETY}}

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

{{CORE_PARAMS}}

{{DIODE_PARAMS}}

## Results

{{RESULT_MATRIX}}

{{FINDINGS}}

{{DESIGNS}}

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
