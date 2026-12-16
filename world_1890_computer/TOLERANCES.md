# First tolerance results (single-diode loop, ONE transfer only)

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

## Limits
* ZERO noise is not modelled, so this does not show that a ZERO stays a ZERO. It
  needs the core's response to short pulses and the loop inductance. More N0
  also shortens switching, which affects noise.
* No diode leakage or capacitance, no inductance, no inverse noise.
* The diode curve is a mean read approximately from fig. A.9.
