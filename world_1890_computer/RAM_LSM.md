# Word-organised (linear-select) metal-core RAM

Question (Joshua): simulate a word-organised metal-core RAM, as a way round the coincident-current
plane (MEMORY_PLANE.md, SENSE.md).

## Summary

* A 256 x 8 memory built only from our own metal-tape cores (the same 0.32 uWb, 0.21 At,
  Gs 0.5075 core as the logic) **works in the model at the book's spreads** (12 of 12 builds;
  see the table for tighter and looser cases). No ferrite, and no half-select noise.
* It reads out **0.17 to 0.22 V** per ONE (open circuit, one sense turn) against 0.073 V for the
  plane's worst case, and **0.012 V** for a ZERO (plane: 0.024 V). The germanium sense chain of
  SENSE.md accepts it with a 5 ohm sense line. The copper-oxide chain designs still fail, even at
  0.4 V, so the chain's later stages are the problem, not the signal.
* After a search (see Retuned designs) it works for tape up to Gs x3 as well, with the information
  current at 0.33 to 0.46 of F0 instead of 0.71.
* It is **not free.** The write has a narrow window: of the write drive (the bias that returns the
  select core to ZERO) only the nominal value passed, with 0.85 and 1.15 times failing; the
  information current passes at 0.85 to 1.15 times; and the cores must be square (S >= 0.9). The select core (256 of them) is 3.2 times the flux of a
  logic core. Slower tape needed a retune (done, see below).
* About 2,400 cores and 256 to 512 diodes for 256 bytes; three or four wires through each memory core.

## Structure (book ch. 24)

Each word has a **select core** S. Its output winding (ns2 = 8 turns) is one loop through
the 8 memory cores of the word (nw = 1 turn each), with a swamping resistor. Read: S is driven
ZERO -> ONE; its output current drives the word's cores toward ZERO; a stored ONE switches and
induces an emf in that bit's **sense winding**. Reading is destructive. Write: S is driven
back ONE -> ZERO and its output current now drives the word toward ONE, at 2/3 of the full
select mmf; the **information winding** carries +1/3 (for a ONE) or -1/3 (for a ZERO), so a ONE gets the
full mmf and a ZERO only 1/3. Cores in other words see only the information current, 1/3 of
full, and no word current. (The book's second write method, section 24.1.)

Selection: the book's core-diode technique (Fig. 24.5). Each S has a drive winding fed
through a diode in a row/column diode matrix (so only the selected core gets current), a
common DC bias winding, and the output winding. The drive overcomes the bias and sets S to
ONE; when the drive stops the bias returns S to ZERO and that return is the write.
The anticoincidence scheme (Fig. 24.4) is analysed below (it was first dismissed because it needs row and column drive to cancel to within F0, about 4 % of the read drive, but the DC bias removes that requirement).

## What the model is (`sim/src/lsm.rs`, `sdloop chain lsm`)

One word cycle on `Net` (net.rs; new `mult` field lets one core stand for many identical
unselected ones): read at 0 us, write window at 16 us, 12 us pulses (1 us edges).

* Cores: S, 8 memory cores, and per bit two unselected-cores (one stored ONE, one ZERO), each with
  multiplicity 127.5, standing for the other 255 words of the bit plane. They sit in the bit's
  sense loop (1 turn each) and get the information current.
* Loops: word loop (S 8 turns, memory 1 turn each, R = 3.5 ohm swamp, 1 uH); per bit a sense loop
  (2 ohm, 1 uH + the cores' own inductance), diode-free.
* Information current, read/write drive of S: ideal current sources (ampere-turns). The bias
  is the write drive of S (2.5 At, in the model a pulse of 12 us).
* Book spreads on flux, F0, Gs, drives (+-11.1 %), plus +-20 % on the resistances.
  Spreads times 1.5 and 2 widen all of them. Test words: ff->00, 00->ff, aa->55, 55->aa, ff->ff, 00->00.
* Passing: after read every core is at ZERO (<= 0.05 left); after write ONE >= 0.95 and ZERO <= 0.05;
  unselected cores unchanged (>= 0.95 / <= 0.05); S fully returned to ZERO and fully set to ONE.
  Margin (positive when passing) = 1 - largest disturbing mmf / threshold on an unselected core.
* Not modelled: creep (cumulative partial switching below threshold); drivers (current sources,
  bias supply, diode matrix, row/column switches); coupling between words and between bit planes;
  wire resistance beyond the one lumped value; temperature; a stray emf from the 255 other
  select cores' reversible flux.

## Design point

First design point (hand pick; see Retuned designs for the better ones). Memory core: 0.32 uWb, 0.21 At, Gs 0.5075 (the logic core). Select core: 3.2 x the flux (about
1.0 uWb; wider tape or more wraps, same F0 and Gs). ns2 = 8, nw = 1, nb = 1.
Read drive 5.0 At (window 4.25 to 7.5), write drive (bias) 2.5 At, information 0.15 At,
swamp 3.5 ohm, pulses 12 us. Word current 0.58 A on read, 0.28 A on write.

## Results

Nominal: read ONE emf 0.221 V, ZERO 0.010 V; disturb of unselected cores 0.71 of F0.
(`sim/lsm_nominal_results.txt`)

| spreads | builds passing | worst margin | smallest ONE emf | largest ZERO emf |
|---|---|---|---|---|
| book x1 | 12/12 | 0.19 | 0.166 V | 0.012 V |
| book x1.5 | 10/12 | -0.08 | 0.142 V | 0.013 V |
| book x2 | 6/12 | -0.21 | 0.119 V | 0.015 V |

(`lsm_spreads_results.txt`; 12 builds each, random seeds.) The failures at x1.5 are a write
that does not complete (ONE 0.93) or a select core not returned to ZERO (0.13 left): the write
window above.

**Window of each parameter** (one at a time, worst margin over 12 builds at book spreads;
negative = failure; factors of the nominal; `lsm_scan_results.txt`):

| | 0.5 | 0.7 | 0.85 | 1 | 1.15 | 1.3 | 1.5 | 2 |
|---|---|---|---|---|---|---|---|---|
| read drive | fail | fail | pass | pass | pass | pass | pass | fail |
| write drive (bias) | fail | fail | fail | pass | fail | fail | fail | fail |
| information current | fail | fail | pass | pass | pass | fail | fail | fail |
| swamp resistance | fail | fail | fail | pass | pass | fail | fail | fail |
| select flux | fail | fail | fail | pass | fail | fail | fail | fail |
| pulse length | fail | fail | fail | pass | pass | pass | pass | pass (see note) |
| sense loop R | fail | pass | pass | pass | pass | pass | pass | pass |
| sense turns | pass | pass | pass | pass | pass | fail | fail | fail |
| words in the plane | pass | pass | pass | pass | pass | pass | fail | fail |

The write drive and select flux windows are narrow: only the nominal value was found to pass,
so the true window is somewhere under +-15 % (I did not scan finer). The likely reason a larger
select flux fails is that the select core then needs more than the pulse to return to ZERO after a
word of all ZEROs (the return time is about 8 x flux / (R x current), 8 us at the design point in a
12 us pulse, from a trace, not a measurement of each failure); this is the trade of swamp
resistance, S flux and pulse length.
The scan's 2 x pulse entry came from an earlier version of the test whose write window was fixed at 16 us, so the read pulse overlapped it; with the window now following the pulse length, 24 us passes 12/12 (lsm_gs_results.txt).
At fewer than 255 other words the sense loop is easier. A driver better than the book's +-11 % may widen the window (td=0.03 still left one failing
build at an older setting, so some of the narrowness is the core spread, not the driver).

**Squareness** (design point unchanged, 12 builds, `lsm_squareness_results.txt`):
S = 0.95: 12/12; 0.9: 12/12; 0.85: 11/12; 0.8: 7/12; 0.7: 1/12. Needs S >= 0.9
(the logic adder works to 0.8). The ZERO emf grows with poorer squareness (0.006 V at 0.95, 0.025 V at 0.8).

**Slower tape** (`lsm_gs_results.txt`): at the first design point Gs x2 with 24 us pulses passes 0/12, and
three hand tries also fail. A search (Retuned designs) then found designs that pass 12/12 at Gs x1, x2 and x3.

**Sense chain** (`lsm_chain_results.txt`; chain design of SENSE.md, 5.1 uH sense line):
germanium output ONE 1.000, ZERO 0.000 at sense-line resistance 0.7, 2 and 5 ohm, nominal
and 10 random builds. Copper oxide: 0.000 for all three designs, at every input from 0.073 to 0.4 V.

## Retuned designs (search, added 2026-12-21)

The first design point was my hand pick (information current 0.15 At, ONE write mmf 0.43 At,
k = 2.05 in the book's notation). A random local search over swamp, select flux, drives,
information current and pulse length (`sdloop chain lsm gm=.. search`, 7 builds, book spreads,
scored by the worst margin) found better ones with a **lower information current**. Files:
`lsm_search_gm*.txt`, `lsm_retune_gm*_results.txt`.

| tape | swamp | S flux | read | write bias | info | pulse | ONE emf | disturb (x F0) | x1 | x1.5 | x2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gs x1 (B) | 3.07 ohm | 3.75 x | 7.41 At | 2.26 At | 0.086 At | 16.4 us | 0.31 to 0.40 V | 0.41 | 12/12 | 6/12 | 2/12 |
| Gs x2 (A) | 2.43 ohm | 4.93 x | 7.99 At | 2.41 At | 0.097 At | 25.1 us | 0.18 to 0.23 V | 0.46 | 12/12 | 8/12 | 6/12 |
| Gs x3 (C) | 2.10 ohm | 5.77 x | 5.92 At | 2.34 At | 0.069 At | 37.3 us | 0.08 to 0.11 V | 0.33 | 12/12 | 6/12 | 2/12 |

Passing counts are for 12 builds (seeds 1 to 12; the search used seeds 0 to 6, so these are partly
new builds). The search scored only the book's spreads, so these designs have **less** room at 1.5x
than the first design point (10/12) but much less disturbance of the unselected cores (0.33 to 0.46
of F0 instead of 0.71), which is what the creep risk depends on. They need longer pulses
(16 to 37 us, so the read and write each span more than one 14 us logic phase) and a select core
3.7 to 5.8 times the flux of a logic core. So **slower tape does work**; my earlier "fails" was an
untuned design. Gs x3 gives only 0.08 to 0.11 V at the sense winding, which the germanium chain's
threshold accepts: the germanium chain gives ONE 1.000 and ZERO 0.000 at sense-line resistance 0.7 and 2 ohm for nominal and 10 builds, but at 5 ohm one of the 10 builds loses the ONE (`lsm_chain_gm3_results.txt`). Together with the 2 ohm minimum below, the sense loop should be about 2 ohm for this tape.

**Book tolerance formulas (section 24.2) agree.** With Ir = F0 (the largest current that does not
switch) and Iu the smallest full-switching current, k = Iu/Ir, the conditions are
Iw(1-x) + Ii(1-y) >= Iu (write ONE), Iw(1+x) - Ii(1-y) <= Ir (write ZERO) and Ii(1+y) <= Ir
(information current alone must not switch). For equal tolerances x = y this gives about 24 %
at k = 1.6 (the book's figure) and about 14.5 % at k = 2.05. My first design point had
k = 2.05 (0.28 + 0.15 = 0.43 At against 0.21), and the scan found a window of less than 15 %,
which matches; design B has 0.251 + 0.086 = 0.337 At, k = 1.6. So the narrow window was a choice of
k, and the book's own advice (low k, slower write) widens it. The price is a longer write.

**Sense-loop load** (`lsm_senseload_results.txt`, design B, 12 builds): the sense loop must not be
a near-short during the write. At 0.5 ohm 0/12 pass, 1 ohm 6/12, 2 ohm and above (even 200 ohm,
nearly open) 12/12: the current the write induces in the sense winding is a disturb on the 255 other
words. So the loop needs at least 2 ohm in total (the wire of 255 passes gives several; a series
resistor can add), and SENSE.md's chain passed with 0.7, 2 and 5 ohm, so 5 ohm is a safe choice.

## Peripheral circuits (estimates only, not simulated)

* **Bias supply** (write drive of 2.3 to 2.6 At on all 256 select cores in series): with 5 turns,
  0.5 A through about 1,280 wire passes (about 80 m of #30, 27 ohm, 13 V). A 24 V battery with a
  22 ohm series resistor holds that to about +-5 % for a 5 % battery sag, plus about +-4 % from
  copper's temperature coefficient over 20 K: inside the +-11 % assumed, not by a large factor.
* **Selection diodes:** read drive 7.4 At with 10 turns is 0.74 A per selected diode.
  Germanium or silicon: trivial. Copper oxide at 0.155 A/cm2 (RECTIFIERS.md) needs about 4.8 cm2
  (a 2.5 cm disc) each, 256 of them.
* **Row and column drivers (about 32):** the drive winding sees Np x select flux of about 10 x 1.2 uWb
  = 12 V-us, so about 4 V at 0.74 A for 3 us: some 40 times the power of a logic transmitter loop
  (1.6 V at 0.1 A). They need power cores, not logic cores. Not designed.
* **Bipolar information driver:** two diode loops per bit (aiding and opposing, two information windings
  per memory core, so four wires through each). 0.09 A through 256 passes (about 2.5 ohm, 4 uH) needs
  about 0.6 V, which a standard 31-turn transmitter core (1.6 V, 0.1 A) can supply.

## Count and wiring (256 words x 8 bits)

| item | number |
|---|---|
| memory cores | 2,048 |
| select cores (3.2 x flux) | 256 |
| diodes for core-diode selection | 256 to 512 (not simulated; carry 0.5 A pulses) |
| row and column switches/drivers | about 32 (not designed) |
| sense chains (SENSE.md, 5 cores) | 8 x 5 = 40 |
| information driver loops | 8 to 16 (bipolar, see below) |

Wires through each memory core: word (1 turn), sense (1 turn) and an information winding
(1 turn, but either sign: either a bipolar driver or two windings), so three or four.
Each select core: drive, bias, 8-turn output. Compare the plane: 2,048 cores, 3 or 4 wires, but 97 mV
signals with half-select noise limiting the size (MEMORY_PLANE.md).

## Where this leaves RAM

For 256 bytes the word-organised memory is the better first choice: all cores are of the
logic type, the signal is 2 to 3 times the plane's, there is no half-select noise, and the sense chain
of SENSE.md works. Its weak points are the narrow write window and the information
current seen by the 255 other words of each bit plane, so the **creep** the model leaves out matters most:
cores in 255 other words see 0.71 of F0 (nominal) to about 0.8 (worst corner) on every write and
a real tape core may drift under that many repeats. A check by experiment on a wound
core would settle it. If it drifts, the information current has to fall and the window shrinks further.

## Open

* Creep under repeated sub-threshold information current: needs hardware, see experiments/EXPERIMENT_CORE_CREEP.md.
* Power drivers for the select matrix and the bias supply: estimated above, not designed or simulated.
* Copper-oxide chain: still fails at these signal sizes (earlier result).
* Search at 1.5x spreads for designs that keep the low disturb and the wider window.
* The select cores' reversible-flux noise from the 255 other words, and word-to-word coupling.


## Anticoincidence select (Fig. 24.4) instead of the diode matrix

Why: the Cu2O disc matrix does not work (MATRIX.md: the disc capacitance sends displacement current through the unselected windings; the rerun of this model with
the real select waveform passes 0 of 12 builds). The anticoincidence drive has no discs at all.

Structure: each select core has a row winding, a column winding (10 turns each, in series along the 16 cores of its row or column), the DC bias winding (2.5 At, toward ZERO)
and the output loop. Read: the selected row carries current Is toward ONE (7.5 At total, net 5.0 At after the bias); every column except the selected one carries
an opposing current of about the same size. Then the selected core sees the row alone and switches; the 15 other cores of its row see row minus column (about 0); the
other 240 cores see the column current alone, toward ZERO, which they already hold. The selected column is open (no current), so its winding does not short the
switching flux. Write: the row stops and the bias returns the selected core, as before; the model of the selected word is unchanged (margin 0.29, 12 of 12).
Drivers: 16 row and 16 column current sources of about 0.73 A (a battery behind a series resistor, 10 V and about 13 ohm, with a PMA power core as the switch);
the column driver is on in the read except for the selected column, so the column decode is `read AND NOT colsel` (16 inhibit cores). No discs, no leakage,
no matrix voltages, and no sneak paths since the select cores are driven by current.

Results (`sdloop chain lsm` with `LSM_ANTI=case,mismatch,skew`; `sim/lsm_anti_results.txt`; stored-core flux change per access, worst of 12 builds at book spreads):
* **Amplitude:** with the bias on, a column current from 30 % too large to 30 % too small leaves the 15 cancelling cores unmoved (keep 0.002 to 0.015, select core
  stays ZERO). Without the bias winding the cancellation must hold to 5 %, and 5 % too much row current already leaves a core 4 % switched (the book's
  tolerance statement); with the bias the tolerance is about 30 %.
* **Timing:** the row and column currents must start together. A column current late by 0.25 us: keep 0.001; 0.5 us: 0.021 (accumulates to 0.14 after 20 accesses in the worst
  build); 1 us: 0.22; 2 us: 0.64. So the edges must match to about 0.25 us, with the currents rising in 1 us.
* **Noise from the column current alone:** the 240 cores that see only the column current disturb stored ZERO cores in their words by 0.014 to 0.022 of the core flux
  per access (stored ONE are not moved); it did not accumulate over 20 repeated accesses in this model (the same value each time). The bias-only case gives 0.005.
* The information current and select-core behaviour are as in the baseline.

Not modelled: the inductance and resistance of the row and column lines (160 turns each; the switching core sees the row line as a transformer and the column line,
open, as an open winding), the real rise times of the 32 current drivers and their edge matching (the 0.25 us requirement is the hard one), the bias supply, and
the heat in the 15 driven columns (15 x 0.73 A x about 1 V for 12 us). Costs: 4 windings through each of 256 select cores (the discs, 1,230 cm2, are gone); 32 current drivers.

### Row and column lines (full 16x16 array, `sim/src/lines.rs`)

The lumped model above treated one select core. `sdloop chain lines` builds all 256 select cores (3.2x logic flux, book spreads), 16 row loops (+10 turns) and 16 column loops (-10 turns), the DC bias on every select core, the selected word's output loop (8 turns on S plus its 8 memory cores, 3.5 ohm), and a probe word: the same-row neighbour with its own output loop and 8 memory cores. Each line is a current source: a battery VB behind a series resistor (VB/0.75 A minus the line resistance, nominal 40 V, line R 1.1 ohm) with inductance L (nominal 5 uH) and a 0.2 us switch ramp. The selected column is undriven but closed through its own resistance. The information current also runs through the probe word's memory cores (a bit line passes every word). Pass: S switches fully and returns, selected word reads and writes correctly, no unselected S core above 0.05 of its flux at the end, probe-word memory change under 0.05. Results: `sim/lines_results.txt` (12 builds, spreads x1; 0.4 s per build).

Nominal: 12/12 builds pass; row current reaches 90 % at 0.43 us, peak 0.90 A; worst unselected S flux excursion 0.005; probe word unchanged (0.000).

| Variation | Result (builds passing of 12; worst unselected S flux; worst probe-word change) |
|---|---|
| Line L 1, 5, 20, 50, 100 uH | 12/12 all; flux at most 0.008; probe 0.000 |
| Driver start-time spread 0.1 / 0.25 / 0.5 / 1 / 2 us (L 5 uH) | 12 / 12 / 11 / 9 / 5 of 12; flux 0.09 / 0.23 / 0.42 / 0.73 / 1.00; probe 0 / 0.013 / 0.055 / 0.146 / 0.307 |
| Same spreads with L 20 uH | 0.25 us 12/12 (flux 0.15), 0.5 us 12/12 (0.32, probe 0.019), 1 us 11/12 (0.63, probe 0.065) |
| Column current error -30 / -20 / +20 / +30 / +50 % | 12 / 12 / 12 / 9 / 0 of 12 (probe 0.012, 0.008, 0, 0.055, 0.079) |
| Battery VB 8 / 12 / 20 / 80 V | 2 / 12 / 12 / 12 of 12 (compliance: the current source must hold 0.75 A) |
| Selected column open (1e4 ohm) / shorted to 0.1 ohm | 12/12 (flux 0.13) / 0/12 (a short acts as a transformer secondary and kills the select) |
| DC bias 1.5 / 2.0 / 3.0 At | 11 / 12 / 12 of 12 |

Findings. Line inductance helps: it slows the edges and cuts the flux that skew leaves on unselected cores. The real limits are (1) the 32 drivers' start-time spread, which should stay under about 0.5 us (about 1 us with L 20 uH), (2) column current above the row current by more than about 20 % (the unselected cores in the selected row then see net mmf toward ONE), (3) battery compliance of at least about 12 V, and (4) the selected column must be open or high resistance, never shorted. How much skew real PMA drivers give has not been derived. If driver start follows the power core finishing its switch, the spread is the core's switching-time spread; a few percent of a 28 us level would be about 0.5 us, in the marginal zone, so use L about 20 uH and a common release clock, and check this with the netlist timing. An earlier run of this model showed neighbour-word changes of 0.11-0.18; that was a bug (the probe memory cores were initialised with the select word's flux rather than their own spread flux) and is fixed.

### How much edge skew the real drivers give (`sdloop chain drvskew`, `sim/drvskew_results.txt`)

Driver model: a control core (29-turn half-sine clock drive, 0.5 A peak, 28 us phase) hands its output to the control winding of a series switch core (10 turns, 3.2 uWb) that blocks the 40 V battery for N x flux / VB = 0.8 us, then the line current rises. Book spreads, 2,000 builds:

* Hand-off (switch core 5 % moved): mean 0.98 us, sd 0.015 us, **range 0.09 us** (0.13 us at spreads x1.5).
* Blocking time: flux spread +-7.8 % gives +-0.06 us (range 0.12 us).
* Clock amplitude is the big term: the start moves with the clock peak (0.35 A: 1.29 us, 0.5 A: 0.98 us, 0.7 A: 0.76 us). If the 32 drivers sit on strings whose amplitude differs by +-25 %, the start spread is about 0.35 us; if they share one string and one source it is common-mode and drops out.

Worst-case sum is about 0.5 us, root-sum-square about 0.4 us, so the 32 drivers are inside the 0.5 us limit (5 uH lines) and inside the 1 us limit (20 uH lines). Rule: put all 32 select drivers on one clock string. Not modelled: the load of the real switch core's main winding on the control loop, release (turn-off) edges (the same model applies), temperature drift of the cores.
