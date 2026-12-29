# World_1890-A computer: what goes wrong in these designs, and how it gets found and fixed

Date: 2026-12-28. This covers the work recorded in this project's computer documents and simulations (demo rungs, core materials,
clock driver, information count, whole-CPU analog run). It lists the kinds of problems found, how each was found, what was done, and what is still open.
Figures come from the files named; nothing here has been built, so every "works" means "works in my simulation".

## 1. Summary

| # | Type of issue | How found | Fix or status |
|---|---|---|---|
| 1 | Model and real part disagree (diode, core, driver) | Simulating the demo with the real 1N4148 curve, a real driver | Re-tuned values; model now uses the silicon diode; open: bench measurements |
| 2 | Narrow tolerance windows (core threshold, switching constant, clock) | Scans over spread, corners, random builds | Limits written down (threshold up to about 3x book, Gs 2-3x); BOM and turns set inside them |
| 3 | Signal-level degradation through a logic chain | Closed-loop whole-CPU analog run | Fixed in simulation: cause was two inhibit windings sharing a loop; one loop per inhibit winding + clock 45 units, no extra cores |
| 4 | Errors that average out in small tests but not in 3,500 cores | Whole-CPU run vs single-rung runs | Tail risk quantified; selection, trimming or restoring needed |
| 5 | Materials not obtainable from 1890 stock | Core-material survey | Four routes ranked; melt-spun Co ribbon best; open |
| 6 | Information cost counted with the wrong tool | Info count review | Both LZMA and Huffman reported; ESTIMATE.md convention kept |
| 7 | Safety hazards in experiment instructions | Review of experiment documents | Safety text, SVG schematics, no lead or galena, no drain disposal of Cu2O or scale |
| 8 | Bugs in my own simulators and scripts | Cross-checks, implausible results | Fixed and recorded below |

## 2. Issues by type

### 2.1 Model versus reality (diodes, drivers, cores)

- **Problem.** An early rung-2 design assumed an idealised diode and drive. With a real silicon 1N4148 (forward drop grows with current, 4 pF),
  and an unregulated MOSFET plus series-resistor clock driver from +100 V, the working window moved. The clock must scale with the core threshold
  (about 34 units, 3.8 At, at the model threshold; about 110 units at 3x threshold).
- **How found.** `sim/src/rung2.rs`, `rung1.rs` and `clockdrv.rs` were run with `Diode::Silicon`, random builds and corner cases (slow, fast, random seeds).
- **Fix.** The demo design values were retuned: clock turns 10, output 12, data 2, inhibit 3, write 10; 5 diodes per loop; loop L 40-70 uH; Rt 2.7 ohm;
  probe resistor 47 ohm; flyback diode on the string choke; on-time at least 9 us. `experiments/BOM.md` and `DEMO.md` were changed to match.
- **Still open.** The model constants (flux, threshold, switching constant, diode k, loop R) are literature-based and need measuring on the real
  demo cores; `experiments/bom.csv` is stale (still lists the old diode count, resistor and driver rows).

### 2.2 Narrow tolerance windows

- **Problem.** A logic loop works only inside a window of core threshold, switching constant Gs and clock amplitude.
- **How found.** Scans in `sim/rung2_highthreshold_scan.txt` and `rung2_thick_tape_scan.txt` (20 random trials per point).
- **Result.** Threshold up to about 3x book passes (5x passes 19-20 of 20 but the loop current of 1.8-2 A exceeds the 1N4148 rating; 8x and more fail).
  Gs up to 2-3x passes (2x: 20/20; 3x: 20/20 but the slow corner is marginal at 0.59; 5x: 17/20; 10x: 0/20). Phase length 14 versus 40 us made no difference.
  My prediction that thick tape would tolerate about 30x in Gs was wrong and is documented as measured.
- **Fix.** Core material choice is constrained by these limits (see 2.5); values in the BOM are set well inside them.

### 2.3 Signal-level degradation (the main finding of the whole-CPU run; RESOLVED, see the end of this section)

- **Problem.** In the physical netlist (3,610 cores, 38 levels), an inhibit core, and NOT which is built as an inhibit, with a = ONE, b = ZERO and full inputs
  outputs a ONE of only 0.56-0.83 of saturation. Delay and OR cores output 1.00. A later stage that reads a weak ONE as its inhibit input
  inhibits only partly and fires wrongly; a weak ONE as a signal input stays weak. Resync runs (every core reset to its digital value before its read) hid this.
- **How found.** `netlist_sim/src/analog.rs` (every core a switching core with its own spreads, every sender a diode loop, level by level).
  Closed loop (`NS_ACLOSED=1`, analog register state carried to the next tick): seeds 1 and 2, K1 ticks 0-29: wrong register capture in 15 and 19 of 30 ticks, RAM and ARM wrong.
- **What did not fix it** (`runs/fix_*.txt`): lower reversible flux, longer phase, stronger clock, 8 or 12 diodes, turns 1/2, 3/4, 3/5, 4/5,
  Ni 4 (worse), Ni 2.5 or 2.75 (better single level, still fails closed loop).
- **Probable cause (not proved).** The rising inhibit receiver induces a few volts in its inhibit winding, which drives current through the loop of the ZERO sender.
- **Fix that works in simulation.** An ideal restoring stage after every inhibit/NOT (above 0.5 flux read as a full ONE): closed loop passes, 0 wrong cores, RAM and ARM correct,
  two seeds, 8 ticks. Cost of the real version: about 520 extra delay cores (+14 %) and an extra level per inhibit on a path. Not yet in the mapper.

### 2.4 Tail risk at scale

- **Problem.** Single-rung runs pass with margin to spare. A CPU of about 3,500 cores gives a rare weak core many chances, and one failed core is fatal.
- **How found.** Resync sweep, 8 sampled K1 ticks per build: 5 of 7 builds at book spreads passed; the other two had one inhibit core at 0.46 flux.
  At 1.5x book spreads every build had wrong inhibit/NOT reads (about 20-35 per 8 ticks), at 2x about 62. Earlier stuck-at fault runs showed almost every stuck core is fatal.
- **Fix.** Headroom is roughly 1.0-1.3x book spreads. Remedies are matched or selected cores, trimming, a restoring stage (2.3), and fewer unrestored inhibit levels.
  Not yet quantified together.

### 2.5 Materials obtainable in the 1890s

- **Problem.** The model needs square-loop, fast-switching cores; the 1890s offer iron wire, plain tape and no ferrite.
- **How found.** Survey in `CORES.md` (update 2026-12-28), with an eddy-limit estimate Gs about Bs t^2 / (8 rho) (thin tape is wall-limited, so this is rough).
- **Result.** Ranking: (d) melt-spun Co-based ribbon, (a) NiFe tape, (c) ferrite (6 Oe or more for fast cores), (b) plated wire (memory only).
  Melt-spinning has its own hazards, listed in the document. No experiment document for melt-spinning has been written.

### 2.6 Information accounting

- **Problem.** The information count must follow the ESTIMATE.md convention and a coder the shop computers can run.
- **How found.** Review; the user pointed to `tools/corpus_huffman.py` (added 2026-12-24 because LZMA needs more memory to decode than the shop computers have).
- **Fix.** Both coders reported always. One computer: 0.14-0.16 Mbit LZMA2, 0.25-0.26 Mbit Huffman; nine computers 0.19-0.27 and 0.34-0.37;
  about 7 % (one) to 10 % (nine) of the 3.7 Mbit total. An early version had used `measure.py`'s comment stripping, which is not the convention; it was reverted.
  Caveats: Rust mapper with test code is an upper bound; Huffman does poorly on the regular netlist (structured coding might halve it, not built).

### 2.7 Safety of experiment instructions

- **Rules held to:** adequate safety text for lead, repeated or production-scale exposure and OSHA-cited hazards; copper(I) oxide dust is toxic when inhaled;
  experiment documents carry SVG schematics or setup drawings; no lead or galena contacts; Cu2O waste and scale are never said to be drain-safe.
- **Open.** Melt-spinning, if written up, needs the same treatment.

### 2.8 Errors in my own tools and work (and how they were caught)

- Analog layer, first run: constant (ONE) and source cores were read at their nominal level instead of one step before their consumers. Found because tick 0 failed at level 1.
- Analog layer: the inductance and diode-capacitance terms used the running iterate instead of the previous time step. Found by comparing with `sim/src/net.rs`.
- Cascading failures made early results look worse than they were; resync mode isolated cores, and later proved too optimistic (2.3). Both are kept and labelled.
- Info count used a stripped corpus and an invented equivalent of the compression script; corrected after the user's pointer (2.6).
- The Gs prediction for thick tape was wrong (2.2); the ESTIMATE.md target file was assumed wrong (it is the lathe/arm document in the project).
- Sweep jobs write their output only when they finish; one batch looked failed but was still running.

## 3. Method that has worked

1. Put the design in a simulator with the real part curves.
2. Scan one parameter at a time to find where it stops working, then set the BOM inside the window.
3. Run random builds and slow/fast corners, never only the nominal case.
4. Check the same design at a larger scale, since tails grow with part count.
5. Compare against a stricter test (closed loop) before trusting a resync pass.
6. Record every failed prediction and bug next to the result.

## 4. Open items, in order

1. Done 2026-12-28: single-gate test proved the shared-loop cause, and the fix passes the closed loop on 4 of 4 builds at book spreads. Next: K3 and more ticks, 1.5x with selected cores, a single-gate test for OR/delay pairs, and updating the BOM, winding counts and clock driver for the fix.
2. (done, see 1) the shorted-turn explanation is confirmed by `netlist_sim inhtest`.
3. Measure real demo cores and Cu2O discs; replace model constants.
4. Update `experiments/bom.csv`, `OPEN_ITEMS.md` and `TOLERANCES.md` with these findings.
5. Clock distribution and a two-phase clock (the analog run uses one clock string per level).
6. Optional: melt-spinning experiment document; structured tape coding of the netlist.

## 5. Limits of this report

All results are from my own models (`sim/`, `netlist_sim/`) with literature-based constants. The whole-CPU runs sample 8 ticks per build (closed loop 8-30 ticks), core spreads are
independent draws, memory and sensing are digital, and one clock string per level is assumed. Details and raw outputs: `netlist_sim/ANALOG.md`, `netlist_sim/runs/`, `sim/*.txt`.

### Update (end of 2026-12-28): the 2.3 problem solved
- **Cause shown:** pairs of inhibit/NOT cores shared one loop for their inhibit windings (and one for their +2 windings). With two inhibit receivers rising together, their emfs add in the idle ZERO sender's loop, the diodes conduct, and the current opposes the rise.
  Single inhibit core: ONE output 1.000; two sharing the loops: 0.62-0.79; two with one loop per inhibit winding: 1.000 (`netlist_sim inhtest`).
- **Fix:** one loop per inhibit winding (+230 loops, +1,150 diodes, +2,760 turns, no extra cores or levels), 5 diodes, clock 45 units. Closed loop at book spreads: 4 of 4 random builds pass (K1 ticks 0-7). At 1.5x and 2x it fails again, so selected cores are still needed.
- **Things that did not help or were not needed:** ideal and real restoring stages (the mapper option `NS_RESTORE` costs 4,282-5,016 cores at T = 42-54), more diodes, other turns ratios, larger N1, and 3 diodes (with 45 units ZERO noise returns).
- **New caveats:** the fix changes the BOM, winding counts and the clock driver (0.51 A at 10 turns); peak loop current 0.45-0.5 A is at the 1N4148's repetitive rating; the new wiring rule must be checked in the rung 2 and 4 wiring lists.
