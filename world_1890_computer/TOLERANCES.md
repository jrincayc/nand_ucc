# First tolerance results (single-diode loop)

(Status 2026-12-28: this page is the book design with germanium or Cu2O diodes. The demo's silicon-diode values, the single-rung limits and the whole-CPU analog run are in "Update 2026-12-28" at the end.)

Code: `sim/`. Output: `sim/results.txt`. Circuit: the book's N2=4 design
(N0=29, N1=31, two receiving cores), germanium diode, ferrite bobbin core.

Check against the book: switching 6.44 us (book 6) in the slow case, 5.56 us
(book 5.54) at high drive, loop current 0.098 A (book 0.107).

| parameter, alone | largest spread | book assumes |
|---|---|---|
| core flux | +-9% | +-8% |
| threshold | +-7% | +-5% |
| switching constant | +-12% | +-7% |
| drive current | +-12% | +-11% |
| diode drop | +-19% | +-15% |
| loop resistance | +-67% | +-43% |

All spreads together can grow only 1.04 times: the published design has almost no
spare margin on ONE transfer, as expected of a worst-case design.

Diode drop raised (book spreads), N1 and N2 unchanged: x1.5 needs N0=35,
x2 needs 43, x3 needs 69 (from 29).

## ZERO reads
(Corrected 2026-12-16: the first figures used the mean diode drop, not the
low one, and understated the noise.)
Model from fig. 9.5: a ZERO read is a reversible linear inductance, flux
(1-S)/(1+S)*Phi_s at F_S = 5*F0. Fraction of the receiving core switched per
ZERO read (book design, N0=29); it accumulates over repeated reads:

| squareness S | L=0 uH | 3 | 10 | 20 |
|---|---|---|---|---|
| 0.95 | 0 | 0 | 0 | 0 |
| 0.90 | .048 | .020 | 0 | 0 |
| 0.80 | .194 | .152 | .073 | .008 |
| 0.70 | .358 | .316 | .224 | .113 |

A weak signal shrinks from core to core only if below about 0.05 of full (0.09
with the raised N0 used for higher diode drops).

Series inductance costs little on a ONE: N0 = 29, 30, 31, 36 at L = 0, 3, 10, 20 uH.
So at S=0.9 (the book core's minimum) 10 uH with N0=31 removes the modelled noise.
Squareness is then the core property to measure first: at S=0.8 noise remains even
at 10 uH.

## Chain of stages (first search; superseded in part by GATES.md)
 (`cargo run --release -- chain`)
10 cores, two clock phases, 20 bits, one core driving one. Margin = smallest ONE
minus largest ZERO at the far end, worst of the slow and fast corners; a design
passes at 0.5 or more. 375 combinations of N0, N1, N2 and L were tried.

The earlier single-disc limits table was WRONG and is withdrawn: inverse noise
was driven backwards through the diode. It flows forward, so a low knee voltage
lets it through.

| diode, S = 0.9 | book turns, L=10 | designs passing |
|---|---|---|
| germanium | 0.80 | 25 |
| cuox 0.2 cm2 | fails | 15 |
| cuox 0.4 cm2 | fails | 11 |
| two discs in series (0.2 to 0.65 cm2) | fails | 4 to 8 |

At S = 0.8 germanium has 10 passing designs and copper oxide none.

Best-behaved copper oxide design: one 0.2 cm2 disc, N0=38 N1=24 N2=4, L=25 uH,
margin 0.97. Changing one thing at a time it survives: drive turns +-10%,
L +-10%, area x1.4, capacitance x0.7 to x1.4, knee x0.7, reverse 500 ohm cm2.
It fails with: area x0.7, knee x1.4, reverse 100 ohm cm2.

The best designs are at L = 25 uH, the largest tried, so the range should be widened.
Data: `sim/chain_results.txt`, `sim/chain_check.txt`.

## Limits
* A "0" means the loop current never reached the sharp noise threshold
  (F0p = 0.15 A-t) assumed here. Real cores have a soft knee, so expect some noise.
* The noise threshold, Gs for short pulses and the linear ZERO flux are model
  assumptions, not measurements on any core we could make.
* Outside the chain test, back-loop loading is not modelled. Fan-out above one has
  only been checked on a single transfer. No temperature, no clock skew.
* The diode curve is a mean read approximately from fig. A.9.

## Per-gate failure vs tolerance spread, and what it means for yield
`sdloop chain gatetail` (`sim/gatetail_results.txt`): 200 random builds of the inhibit, OR and NOT gate per spread scale
(x1 is the book spread; Cu2O 0.2 cm2 gets 10 percent of x on the disc terms), failing means ONE-ZERO margin below 0.5.

| gate | x1 | x1.5 | x2 | x2.5 |
|---|---|---|---|---|
| ge inhibit | 0/200 | 1/200 | 16/200 | 60/200 |
| ge or | 0/200 | 0/200 | 6/200 | 45/200 |
| ge not | 0/200 | 1/200 | 16/200 | 51/200 |
| cu0.2 inhibit | 0/200 | 2/200 | 11/200 | 60/200 |
| cu0.2 or | 0/200 | 0/200 | 5/200 | 40/200 |
| cu0.2 not | 0/200 | 2/200 | 18/200 | 60/200 |

Probit fit through x1.5, x2, x2.5 (inhibit, about 1, 7, 28 percent): z = -3.34 + 1.86 (x - 1), so the tail extrapolates to about
4e-4 per gate at x1 (consistent with 0/200 there; the x1 figure is an extrapolation, 200 builds cannot see it). Treating every
failing core as stuck (README scan: nearly every stuck core is fatal), yield of a machine is exp(-N p):

| spread scale | p per core | CPU (3,364 cores) | whole computer (12,000 cores) |
|---|---|---|---|
| x0.5 | 9.8e-06 | 97 % | 88.9 % |
| x0.75 | 7.1e-05 | 79 % | 42.7 % |
| x1.0 | 4.2e-04 | 24 % | 0.7 % |
| x1.5 | 8.0e-03 | 0 % | 0.0 % |

Reading: at book spreads a 12,000-core machine essentially never works first time; at half the book spreads (selected cores,
or tighter core and wire stock) about 90 percent do. Spread reduction by sorting cores was already shown to reach about x0.5
(see above), so sorting plus a tester is the route; plug-in replacement is the fallback. Caveat: tails from 200 builds, a
Gaussian-in-z fit, stuck-at equivalence assumed, no correlation (a bad batch of cores) modelled.

### Check at x0.5 (5,000 builds each)
`GATETAIL_N=5000 GATETAIL_X=0.5 GATETAIL_GATE=inhibit sdloop chain gatetail` (`sim/gatetail_x05.txt`): germanium inhibit 0/5000 failures,
Cu2O 0.2 cm2 inhibit 0/5000. At the fitted 1e-5 rate 0.05 failures were expected, so this cannot confirm 1e-5; it does show the
rate is below about 6e-4 (95 percent bound, 3/5000), i.e. not worse than the x1 extrapolation, and agrees with the fit. A direct
test of 1e-5 needs about 300,000 builds per point (about 45 hours here); a sorting test rig measuring real cores is the better route.

## Update 2026-12-28: demo values and the whole CPU

Demo design (N0 10, N1 12, N2 2, Ni 3, 5 x 1N4148 per loop, L 40-70 uH, clock 34 units = 3.8 At): see MODEL.md. Results:

**Single logic loop (`sdloop rung2`, 20 random builds per point; CORES.md).** Core threshold up to about 3x the book value works (5x passes 19-20 of 20 but loop current of 1.8-2 A is above the 1N4148 rating; 8x and more fail),
with the clock scaled to the threshold. Switching constant Gs up to 2-3x (2x: 20/20; 3x: 20/20 with the slow corner marginal at 0.59; 5x: 17/20; 10x: 0/20). Phase length 14 versus 40 us makes no difference.

**Whole CPU (netlist_sim layer 2; ANALOG.md).** 3,561 listed cores, each with its own spreads, 8 sampled K1 ticks per build, resync mode (every core judged on its own margin):

| spread | result |
|---|---|
| slow corner, fast corner | 0 wrong reads |
| random, book spreads (7 builds counting the 3-diode case) | 5 clean; 2 had one inhibit core at 0.46 flux |
| random, 1.5x book | 20-35 wrong inhibit/NOT reads per 8 ticks in every build |
| random, 2x book | about 62 |

Only inhibit and NOT cores fail (OR, delay and register capture have large margins). Against the stuck-at yield table above (p about 4e-4 per core at x1, CPU yield 24 %): the analog run saw about 1 failing
inhibit read in 3,600 at x1, and 0.3-0.7 % at x1.5, which is the same order as the fitted per-gate tail (about 1 in 100 at x1.5 for a gate), so the two methods agree roughly; neither is a measurement.
Headroom for the CPU is therefore roughly 1.0-1.3x book spreads, as the stuck-at table says (x0.5 needed for 90 % machines).

**[Superseded by the fix at the end of this page.] Closed loop failed regardless of spread** (ANALOG.md): the output ONE of an inhibit/NOT core is only 0.56-0.83 of full flux, and the next stage reads it wrongly. The resync numbers above hide this.
With an ideal restoring stage after each inhibit/NOT the closed loop passes (2 seeds, 8 ticks) with margins still thin: weakest ONE 0.56-0.61, strongest ZERO 0.39-0.48. Selection of cores (x0.5 spreads) and the restoring stage are both needed;
neither has been combined in a run yet.

Caveats: 8 ticks of K1 per build, independent core spreads, one clock string per level, digital memory and sense path, success criterion 0.5 flux.

### Closed loop after the fix (2026-12-28)
Cause found: two inhibit windings in one loop (shorted-turn coupling). Fix: one loop per inhibit winding, 5 diodes, clock 45 units (ANALOG.md, last section). Closed loop, K1 ticks 0-7:
book spreads 4 of 4 random builds pass (RAM and ARM correct; weakest ONE 0.54-0.72 on the worst core types, strongest ZERO 0.14-0.34); 1.5x book: 2 of 2 fail (39-81 wrong reads per 8 ticks, spread over all core types);
2x: fails (212). So the CPU headroom is about 1.0-1.3x the book spreads, as before, but now there is no restoring stage to pay for; sorted cores (x0.5) are still the route to a robust machine and have not been run in closed loop.
