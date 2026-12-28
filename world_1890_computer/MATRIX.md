# Select matrices: sneak paths, disc area and driver current

Tool: `sdloop chain matrix` (`sim/src/matrix.rs`, results `sim/matrix_results.txt`). DC solution of the flat top of a select pulse
for an R x C matrix: a Cu2O disc in series with each core's drive winding at every crossing (forward when row above column),
every line tied to a driver (voltage source, 0.025 ohm) or left open, Newton on the whole network (128 nodes, 4,096 crossings).
Disc: the `cuox.rs` fit (knee 0.43 V, 1.1 ohm cm2 forward, 11,000 ohm cm2 reverse), build spread x1 on area (20 %), knee (10 %),
slope (30 %), reverse resistance (50 %), winding resistance (20 %), 20 builds per row. Core threshold 0.21 At.
Env: `MX_R MX_C MX_N(turns) MX_AREA MX_V MX_RW MX_RD MX_EMF MX_MODE=driven|floating MX_RREV(scale) MX_TRIALS MX_W`.

## Result 1: unselected lines must be driven (push-pull), not left open

Driven: the selected row is at Vs, the selected column at 0; all other rows at 0 and all other columns at Vs. Floating: only the selected
row and column are connected.

| matrix | disc | rrev x | driven: forward current in unselected crossings | floating: forward (toward switching), % of threshold |
|---|---|---|---|---|
| ROM 64x64, 2 turns | 0.5-1 cm2 | 1 | under 1e-5 A, 0.00 % | 3.1 to 6.1 % |
| ROM | 0.5-1 | 0.3 | 0.00 % | 7.8 to 15 % |
| RAM 16x16, 10 turns, 4.8 cm2 | | 1 | 0.00 % | 166 % |
| RAM, 5 turns, 9.6 cm2 | | 1 | 0.00 % | 95 % |
| RAM, 3 turns, 16 cm2 | | 1 | 0.00 % | 72 % |

Floating lines let each leakage current of the other crossings return through a forward path in the selected row and column: that
is a sneak path, and for the RAM it is a partial write of 72 to 500 % of threshold, so the RAM matrix does not work floating, and
the ROM's 3 to 15 % is not acceptable either. **Driven, no unselected crossing ever sees forward current**: every unselected
crossing is zero or reverse biased. Reverse leakage flows through the unselected core's winding in the direction that
holds a core that is already at rest (ROM core ONE, RAM select core ZERO), so it does not disturb it (this holds if the rest state is the one the leakage pushes toward; see open item on ROM restore).

Consequence for the design: all 128 ROM and 32 RAM lines need two-state (push-pull) drivers: rows low when off and high when on,
columns the opposite. The decode outputs are unchanged (the column drivers just have the opposite winding polarity).

## Result 2: selected current, and what the leakage costs the drivers

ROM (2 turns, 1.6 V, 0.25 ohm winding): selected current 0.47 A (0.5 cm2), 0.59 A (0.65 cm2), 0.84 A (1 cm2); 2 turns gives 0.94 to 1.67 At
nominal, worst of 20 builds 0.71 / 0.89 / 1.30 At, that is 3.4 to 6.2 x the core threshold. Agrees with the 0.5-0.85 A of the single-loop
`rope` runs.

Leakage carried by the 126 unselected drivers (driven mode, each unselected crossing has the full Vs reverse across its disc):

| disc | other drivers, all together | per line (63 lines each side) |
|---|---|---|
| ROM 0.5 cm2 | 0.63 A (2.1 A at rrev x0.3) | about 10 mA |
| ROM 0.65 cm2 | 0.82 A (2.7 A) | about 13 mA |
| ROM 1.0 cm2 | 1.26 A (4.2 A) | about 20 mA |

That is more than the select current itself. It is a supply and driver-size item, not a disturb: leakage in each unselected crossing is
about 0.1 mA, 0.2 mAt, 0.1 % of threshold, and in the safe direction. At reverse resistance 10 x worse than the fit the drivers
carry 6 to 13 A, so the reverse resistance of the oxidised discs matters for the power supply: it should be measured
(experiments/EXPERIMENT_COPPER_OXIDE.md).

RAM select (16 x 16, mmf target 6 to 7 At; the back emf of the select core while it switches is taken as 0.4 V per turn of 1.2 uWb in 3 us, an estimate):

| turns | disc each | select current | supply voltage | all 256 discs | other drivers (rrev x1 / x0.3) |
|---|---|---|---|---|---|
| 10 | 4.8 cm2 | 0.73 A | 5.0 V | 1,230 cm2 | 1.1 / 3.6 A |
| 5 | 9.6 cm2 | 1.4 A | 3.0 V | 2,460 cm2 | 1.3 / 4.3 A |
| 3 | 16 cm2 | 2.9 A | 2.4 V | 4,100 cm2 | 1.7 / 5.7 A |

The 10-turn drive of RAM_LSM.md (0.74 A) is the cheapest in disc area. The earlier text in these docs that called 0.58 A the RAM
select drive was wrong: 0.58 A is the word-loop current in the output winding, the select drive is 0.73 A in a 10-turn winding.
With worst-of-20 spread the select mmf is 6.0 At (window 4.25 to 7.5 At in RAM_LSM.md): inside, but only by a margin of about 1.3 At
at the bottom, so disc tolerance counts.

## RAM select transient (`sdloop chain seltrans`, results in `sim/seltrans_results.txt`)

The 16 x 16 matrix with the disc capacitance (0.02 uF/cm2 x 4.8 cm2 = 0.096 uF per disc; a line has 16 discs, so 1.5 uF, the whole array 24.6 uF; the
earlier "25 uF on a RAM line, 175 us to charge" in this file counted 255 discs per line and was wrong), the winding (0.5 ohm, 0.5 uH) and the select core's
back emf, solved in time (backward Euler, nodal Newton on the 32 line voltages, each crossing solved locally). Select core: emf rises linearly with mmf above its
threshold to 4 V at the nominal 7.3 At, until its 1 uWb flux is used up (an assumption, like the 4 V itself).

**The disc capacitance is in series with the winding, so every voltage step across an unselected crossing sends a displacement current through that core's
10-turn winding.** Rising voltage across the disc (forward direction) is the direction that sets the core. The 225 + 30 unselected crossings that share the selected
row or column see the full swing (the unselected columns sit at the reverse-bias level). With stiff drivers (0.05 ohm, 1 us edges) the peak is 6.4 At in an unselected
select core against a threshold of 0.21 At (3,000 %); with the 2.5 At DC bias winding of RAM_LSM.md the set threshold is 2.7 At, and it is still 420 %.
For an edge set by the line RC the peak is about N x Vc / (16 x rd) (16 discs on the line: the discs' charge is shared by the line driver), independent of disc area.
Putting the idle level of the columns at 0 V instead (scheme B, unselected columns rise together with the selected row) only moves the pulse to the release edge:
5.7 At at 1 us, and it needs the edges matched to a few ns.

**Fix: slow resistive line drivers.** Every line driver is a push-pull stage with an output resistance rd, the edge is then the RC of the line (rd x 1.5 uF), and
the series resistance also limits the select current. The selected row source must be Vsel = 0.6 (disc) + 4 (back emf) + 0.73 x (0.5 + 2 rd), the unselected columns
sit at the selected row's line voltage less 0.1 V, Vc = Vsel - 0.73 rd - 0.1; rows and the selected column go to 0 V.
Table (10 turns, 4.8 cm2, 28 us pulse, back emf 4 V; spurious peak is the largest forward mmf in an unselected winding in units of the 2.7 At threshold):

| rd | Vsel | Vc | selected mmf reaches 6.75 At (4.25 At net of the bias) | spurious peak, nominal | worst of 20 builds, spread x1.5 | selected driver peak |
|---|---|---|---|---|---|---|
| 0.05 | 5.0 V | 4.9 V | 0.3 us | 422 % | 592 % | 18 A |
| 0.5 | 5.7 V | 5.2 V | 2.3 us | 179 % | 260 % | 7.7 A |
| 1 | 6.4 V | 5.6 V | 4.0 us | 118 % | 185 % | 5.2 A |
| 2 | 7.9 V | 6.3 V | 6.6 us | 78 % | 131 % | 3.5 A |
| 3.3 | 9.8 V | 7.3 V | 8.2 us | 60 % | 106 % | 2.7 A |
| 5 | 12.3 V | 8.5 V | 9.8 us | 51 % | 91 % | 2.3 A |
| 8 | 16.6 V | 10.7 V | 12.2 us | 44 % | 79 % | 2.0 A |
| 5 turns, 9.6 cm2, rd 3 | 11.7 V | 7.2 V | 9.7 us | 41 % | 71 % | 3.7 A |

* The margin is thin: at book spreads x1 the best usable point is rd 5 ohm, 51 % of the threshold (91 % at x1.5), and the rise to the read mmf takes about 10 us
  (a third of a level), the release about the same. Disc capacitance is the number that sets this (a disc at 3 times 0.02 uF/cm2 would triple the pulse); it is a
  fit from NBS and Conti figures, not a measurement, and it is voltage dependent. It must be measured on the discs (experiments/EXPERIMENT_COPPER_OXIDE.md).
* A voltage-driven disc matrix has no current limit once the select core has used its flux (4 us at 4 V): with stiff drivers the winding current runs away to
  5 to 9 A (55 At). With rd 5 ohm the saturated current is 11 At and the transient peak 27 At while the stored line charge discharges. This does not move memory cores (no flux
  change in S) but it is 2 to 3 A through each disc for a few us and 12 W in the driver. The 5 ohm drivers have two rails (12.3 V for the selected row, 8.5 V for
  the columns), so the drivers are power cores with a supply of about 15 V.
* **RAM_LSM rerun with this waveform: it fails** (`sim/lsm_wave_results.txt`; `MX_DUMP` writes the selected winding's mmf, `LSM_WAVE` feeds it to
  `sdloop chain lsm` as drive = bias - mmf). Ideal pulses: nominal margin 0.29, 12/12 builds pass. With the rd 5 ohm waveform and the planned 2.5 At bias:
  0/12 (read ONE emf 0.52 V but ZERO emf 0.09 V, write fails). Two causes: the slow rise lets the select core start switching at low mmf, which spreads the
  read (ZERO emf 0.1 V in the worst build against 0.012 V), and after release the line discharge drives the winding to about -3 At, which adds to the bias
  and breaks the narrow write window. Best point found by scanning bias (0.6 to 2.5 At), info current (0.10 to 0.25 At) and write start: bias 1.0 At, info
  0.2 At, write window at 13.5 us: nominal margin 0.00 (write ZERO 0.055, disturb 0.94), 0/12 builds pass (worst margin -0.25).
  So **the 16 x 16 coincident RAM select with 4.8 cm2 discs does not work at the disc capacitance assumed (0.02 uF/cm2)**: fast edges switch the unselected
  select cores, slow edges ruin the read and write.
* Options: (1) go back to one driven word line per RAM word (256 lines, the first `memsel`: +1,100 cores, 224 more drivers): no line is shared, so there are no
  unselected crossings to disturb, but each driver sees one disc and its own winding only; not simulated with the LSM yet. (2) discs with several times lower
  capacitance per ampere (a measurement, experiments/EXPERIMENT_COPPER_OXIDE.md). (3) the book's anticoincidence drive: analysed in RAM_LSM.md, it works in the model with the bias winding, with a 30 % amplitude tolerance and about 0.25 us edge matching.
* The ROM matrix (64 x 64, 2 turns, 1 cm2 discs, threshold 0.21 At, no bias) behaves the same way but with more room, because its line holds 64 small discs and the
  select needs only 1.2 At: spurious peak with 1 / 2 / 4 ohm drivers 52 / 39 / 32 % of threshold, select reaches 1.2 At after 1.8 / 2.7 / 4.0 us (rd 2 ohm: 5.6 V
  and 3.8 V rails). Run on one nominal build only (`MX_R=64 MX_C=64 MX_N=2 MX_AREA=1`); spread and the rope read are not rerun with this waveform.
* The unselected-line leakage with rd 5 ohm stays small: unselected row and column voltages move by 0.3 V.

## What is still not modelled

* Line resistance and inductance between crossings (lumped in the 0.025 ohm drivers); 64 crossings of 1 cm pitch is about 0.6 m of wire.
* The ROM transient (driver rise time, the 128 power drivers, which are power cores 40 times a logic transmitter, RAM_LSM.md); the RAM transient is below.
  The select-and-read time of the ROM is still the assumed 2 levels.
* **ROM core restore:** solved in the single-word model, see ROM.md (R5 restore) and `sim/rope_restore_results.txt`: a per-row set winding,
  12 us pulse of 0.6 At or more two levels after the select, 24/24 builds at book spreads x1 and x1.5. Not yet in the matrix model or the netlist.

## ROM line-driver waveform: spreads and rope read (2026-12-27)

Files: `sim/rom_seltrans_results.txt`, `sim/rope_wave_results.txt`, `sim/rope_wave_restore_results.txt`. New hook: `ROPE_WAVE=<file>` (a `t mmf` list written by `MX_DUMP`) replaces the ideal select pulse in `sdloop chain rope`; `ROPE_WSCALE` scales it.

* **Select transient with spreads** (64 x 64, 2 turns, 1 cm2 discs, selected row 5.6 V and unselected columns 3.8 V behind 2 ohm, threshold 0.21 At, 20 builds): worst spurious forward mmf on an unselected core 41 % of threshold at book spreads, 48 % at x1.5; the selected line reaches 1.2 At in 4.8 us and settles at 1.85 At (peak 2.43 At), 1.9 A. At 4 ohm the line settles at only 1.08 At, below the 1.2 At needed, so 2 ohm is the working value (or a higher rail).
* **The waveform has a release undershoot**: the mmf goes to -0.145 At about 2 us after the pulse ends (line discharge), then decays over about 10 us. In the rope read this leaves the word core with up to 0.065 of its flux set (0.078 at x1.5) when the strict criterion "word core fully reset after the read" is applied: only 13 of 24 builds pass that at x1 (10 at x1.5), against 24/24 for the ideal pulse. Raising the amplitude makes it worse (the undershoot grows), lowering it also does not help. The S0 flip and the disturb check pass in 24/24 builds at both spreads, so reading is correct; the partly set word core is not an error because the set pulse of the restore follows.
* **Full cycle (select with this waveform, S0 read, set pulse 12 us), 24 builds each**: 16 sense wires per word, set pulse **1.0 At**: 24/24 at x1 and x1.5 (S0 left after the read at most 0.023); **set pulse 0.6 At: 0/24 and 1/24**, with the ideal pulse as well. The 0.6 At of ROM.md (R5 restore) was found for 8 sense wires (8 wires: 24/24 at 0.6 and 1.0 At, with the real waveform too). So the restore needs **1.0 At (1.0 A, one turn) for the 16-wire word**.
