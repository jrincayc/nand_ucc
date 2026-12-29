# Whole-CPU analog tolerance run (netlist_sim layer 2)

Date: 2026-12-29. Code: `src/analog.rs`, hook in `src/main.rs` (`NS_ANALOG=1`), sweep script `run_analog_sweep.sh`, raw outputs `runs/*.txt`.

## What it does

Every one of the 3,561 listed cores of the physical CPU netlist (3,610 including the 49 duplicated source copies, 38 levels) becomes a
switching core with its own random spreads, and every sender gets the demo's diode loop: a 12-turn sender winding plus up to two
receiver windings in series with a stack of silicon 1N4148 diodes, loop L 70 uH (+-15 %), loop R about 2.8 ohm (+-43 % book), clock
34 units (3.8 At) per level (+-11 % per level string), 14 us phase, 2 us rise, 0.05 us step. Receiver turns are the demo's: +2 per
positive input, -3 on the inhibit input. 3,557 loops, including the 14 capture loops into register cores.
The core and diode models and all spreads are those of `sim/src/rung2.rs` (`MID`, `BOOK`, flux x14.4 for Metglas-class ribbon).

Each tick runs level by level. Before a core is read, its flux fraction is compared with the digital value (`Phys::eval`).
Resync mode (default): after the comparison the core is set to its digital value, so each core is judged on its own margin
and errors do not cascade. A core "fails" if its flux fraction is on the wrong side of 0.5. Source, register and ONE cores
are written digitally each tick (switch-written, as in the demo); register capture is analog and is also compared.

## Results (K1, sampled ticks 100, 2603, 5106, ... stride 2503; 1 tick is about 50 s on one CPU)

| build | diodes | ticks | wrong reads (NOT / inhibit / OR / delay) | weakest ONE (NOT / inh) | strongest ZERO (NOT / inh) | register capture |
|---|---|---|---|---|---|---|
| slow corner | 5 | 8 | 0 / 0 / 0 / 0 | 0.68 / 0.71 | 0.00 / 0.06 | all right |
| fast corner | 5 | 8 | 0 / 0 / 0 / 0 | 0.86 / 0.86 | 0.01 / 0.17 | all right |
| random, book spreads, seeds 1, 2, 4 | 5 | 8 each | 0 | 0.56-0.63 / 0.52-0.56 | 0.35-0.44 / 0.39-0.48 | all right |
| random, book spreads, seed 3 | 5 | 8 | 0 / 1 / 0 / 0 of 3,600 inhibit reads | 0.71 / 0.46 | 0.24 / 0.40 | all right |
| random, 1.5x book, seeds 1, 2, 3 | 5 | 8 each | 8 / 11, 2 / 21, 0 / 24 / 0 / 0 | 0.47-0.62 / 0.31-0.45 | 0.40-0.60 / 0.70-0.92 | all right |
| random, 2x book, seed 1 | 5 | 8 | 15 / 47 / 0 / 0 | 0.39 / 0.37 | 0.81 / 1.00 | all right |
| random, book, seed 1 | 3 | 8 | 0 / 1 / 0 / 0 | 0.52 / 0.46 | 0.30 / 0.32 | all right |
| random, 1.5x book, Ni = 4 | 5 | 4 each | 5-19 NOT, 19-24 inhibit | down to 0.15 | up to 0.62 | all right |

(Fractions are flux / saturation flux, read before the core's own read.)

## What it says

1. **At the demo's design values and book spreads the whole CPU passed in 5 of the 7 builds / corners tested; the other two (random seed 3, and seed 1 with 3 diodes) each had one inhibit core at 0.46 in one sampled tick.** OR, delay and
   register-capture cores have large margins (weakest ONE 1.00, nothing above 0.49 for ZERO), with 20,680 delay reads per
   8 ticks and no failure even at 1.5x.
2. **The weak core type is the inhibit core, and NOT, which is built as inhibit (ONE minus x).** Its margin is the 2-turn positive
   input against the 3-turn inhibit input: ONEs come out as weak as 0.46-0.54 and ZEROs leak up to 0.39-0.48 at book spreads.
   There are about 520 inhibit/NOT reads per tick (450 inhibit + 69 NOT), 3,600 inhibit reads per 8 ticks. Failing inhibit reads: about 1 in 3,600 at 1x (two builds of seven), 0.3-0.7 % at 1.5x and 1.3 % at 2x.
3. **Margins fall off steeply with spread:** at 1.5x book spreads every build had failing inhibit/NOT cores (20-35 per 8 ticks), at 2x
   about 62. So the CPU's headroom is roughly 1.0-1.3x the book spreads (a few percent of margin), much less than a single rung
   suggests: a CPU of about 3,500 cores gives each marginal tail many chances, and any one failed core is fatal.
4. **Three diodes in place of five is about as good here** (seed 1 with 3 diodes: one marginal inhibit core at 0.46 where 5 diodes
   gave none; a single build each, not a statistic).
5. **A larger inhibit winding is worse, not better.** Ni = 4 at 1.5x lowers the weakest ONE to 0.15-0.32 (the inhibit loop of a ZERO
   sender is still driven by its reversible flux and subtracts from the output). So Ni = 3 stays; the way to gain margin is
   in the spreads (matched cores, selected by test), not the turns.
6. Peak loop current was 0.26-0.38 A (0.375 A at 2x), for microseconds; the 1N4148's repetitive peak rating should be checked
   against the datasheet of the part actually bought.

## Caveats

- Only 8 sampled ticks of K1 per build (or 4 for the Ni = 4 runs), not the whole 26,475-tick program: failures are mostly a
  property of the build (the same few cores fail in every tick), so sampling is informative about which cores are weak but not
  about data-dependent cases that the sample never reaches.
- Resync mode isolates each core. A cascade (closed loop) run was not made; wrong cores in the unsynchronised run corrupt later
  levels (seen in development), so the numbers here are a lower bound on how many builds fail without selection or trimming.
- One clock string per level (not a two-phase A/B clock), clock amplitude drawn per level with the demo's 11 % spread; the
  distribution (wire R, voltage drop along the level strings) is not modelled.
- Memory (RAM/ROM) and the sense/tap path are digital in this run, and the taps are loaded by one dummy receiver each.
- Spreads of every core are independent draws; real cores wound and cut together would be correlated.
- Success criterion is the 0.5 flux fraction, not the real downstream behaviour; some 0.46 ONEs might still be sensed correctly.

## Reproducing

```
cargo build --release
./run_analog_sweep.sh 8       # about 40 minutes on 2 CPUs, outputs runs/*.txt (stdout appears when each job ends)
NS_ANALOG=1 NS_AMODE=rand:1 NS_AW=1.5 NS_ATICKS=2 NS_ASTART=100 NS_RAM=256 ./target/release/netlist_sim run \
  data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K1.prog.txt k=4 w=8 mem=6
```
Options: `NS_AMODE slow|fast|rand:SEED`, `NS_AW`, `NS_ASIL`, `NS_AN0`, `NS_AN1/AN2/ANI`, `NS_AL`, `NS_AKF`, `NS_AKGS`, `NS_ARESYNC=0` (cascade),
`NS_ADBG`. Follow-ups: trimmed/selected cores, closed-loop run, two-phase clock, A/B levels, whole program.

## Update 2026-12-28: closed-loop run (no resync), and what it shows

`NS_ACLOSED=1`: nothing is reset between levels, and the register state of the next tick is the analog capture
(the digital reference is recomputed from that state each tick). Runs: K1 ticks 0-29, random builds seeds 1 and 2, book spreads, 5 diodes
(`runs/closed_w1_s1.txt`, `closed_w1_s2.txt`).

| build | ticks with a wrong core | ticks with a wrong register capture | register bits wrong |
|---|---|---|---|
| seed 1 | 28 of 30 | 15 | 15 |
| seed 2 | 29 of 30 | 19 | 27 |

**The closed-loop CPU fails; the resync results above were too optimistic.** The program result was wrong (RAM and ARM different).
Cause, traced with `NS_ADBG` / `NS_AWEAK`: an inhibit core (and NOT, which is one) with a = ONE, b = ZERO and perfectly full inputs
comes out as a ONE of only 0.56-0.83 of saturation. Nothing restores it. A later stage that reads such a weak ONE as its
inhibit input (seen as 0.63-0.81) inhibits only partly and fires wrongly (own flux 0.52-0.87, wants 0), and a weak ONE as a
signal input is weaker again (0.56 -> 0.56). The resync runs reset every core to a full ONE before its read and so never saw this.
So the true limit is signal-level degradation through inhibit/NOT stages, not a single core's margin.

Turns-ratio check (resync, seed 1, 2 ticks, clock not retuned): N2/Ni = 2/3 (demo): no wrong reads; 3/4: 2 NOT + 2 inhibit wrong, 2 OR; 3/5 and 4/5: 14-40 wrong reads in every
type. More turns make it worse at the 3.8 At clock; the clock would have to be retuned with them, which was not done.

Consequences: the demo values (N2 2, Ni 3) pass single rungs and single levels but not a 38-level chain. Fixes to try, in order:
(1) find why the a=ONE, b=ZERO output is low (leakage of the ZERO inhibit sender's reversible flux in the -3 winding is the
suspect: tests with a larger-clock or lower-inductance inhibit loop, or a diode in the inhibit path of lower drop), (2) retune the clock per
(N2, Ni) pair, (3) a restoring stage (more gain: N1/N2 ratio, larger sender winding) after every NOT/inhibit, (4) core selection. None of these is run yet.
Caveat: the model is mine; the loop shape (one loop per sender, two receivers) follows rung 2 but the CPU has not been built, and the weak-ONE effect
may depend on the unmodelled clock distribution and on the loop-grouping choice here.

## Update 2026-12-28 (later): fixing the closed-loop failure

Tests on the weak ONE out of an inhibit/NOT core (a = ONE, b = ZERO, full inputs; 1 sampled tick, random seed 1, resync; weakest NOT / inhibit ONE; `runs/fix_*.txt`):

| change | weakest ONE NOT / inhibit | note |
|---|---|---|
| baseline (N2 2, Ni 3, 5 diodes, 34 units, 14 us, L 70) | 0.56 / 0.63 | |
| reversible flux nearly removed (squareness 0.99) | 0.56 / 0.63 | not the cause |
| phase 30 us | 0.56 / 0.63 | not the cause |
| clock 45 units | 0.54 / 0.66 | not the cause |
| loop L 35 uH | 0.65 / 0.69 | but one ZERO leak at 0.56 |
| 8 diodes / 12 diodes | 0.57 / 0.66, 0.54 / 0.57 | no gain; OR and delay ONEs fall (0.96, 0.66) |
| N2 1, Ni 2 | 0.62 / 0.54 | delay ONE falls to 0.47 and fails |
| Ni 2.5 (not wound-able as is) | 0.73 / 0.80 | ZERO leak 0.45 |

The likely cause (not proved): while the inhibit receiver rises, its 3-turn inhibit winding sees an emf of several volts and drives
current through the loop of the ZERO sender b (a shorted turn through its diodes), which opposes the rise. More diodes do not
stop it. In closed loop Ni = 2.5 or 2.75 still fails (seed 1, 8 ticks: 87-102 wrong inhibit reads, 271-301 delay), because the failure is a
chain: a weak ONE becomes the inhibit input of the next gate.

**An ideal restoring stage after every inhibit/NOT fixes the closed loop.** With each inhibit/NOT read taken as ONE above 0.5 and ZERO below
(`NS_ARESTORE=1`, closed loop, K1 ticks 0-7, Ni 3, 5 diodes, seeds 1 and 2): 0 wrong cores, 0 wrong register bits, RAM and ARM correct
(`runs/closed_restore_s1.txt`, `_s2.txt`). Margins stay thin: weakest ONE 0.56 (NOT) / 0.57-0.61 (inhibit), strongest ZERO 0.39-0.48 (inhibit).
Delay and OR cores restore to 1.00 on their own, so a real restorer is a delay core after the inhibit output.

What this does not settle: the restorer here is ideal; a real delay core after each of the ~520 inhibit/NOT cores adds a level for each
inhibit on a path (T 38 grows) and about 520 cores (+14 %), and its own margin is that of a delay core (large). The mapper has not been changed to
insert them (it would have to re-level and re-balance the delay chains, which already hold 2,371 cores; some inhibit outputs already go
through a delay, and these do not need one). Next steps: insert Dly after inhibit/NOT in the mapper (or only where the output feeds an inhibit
input or another inhibit signal input) and rerun the closed loop with real cores; then 1.5x spreads closed loop.
