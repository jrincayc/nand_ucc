# First tolerance results (single-diode loop)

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
