# Wider search, random parts and the inhibit gate (2026-12-17)

Code: `sim/src/gate.rs`. Data: `sim/wide_results.txt` (L = 40, 60, 100 uH),
`sim/narrow_results.txt` (L = 10, 25), `sim/gate_results.txt`. Run with
`cargo run --release -- chain wide|narrow|gate wide_results.txt narrow_results.txt`.

## Passing 10-core chains (worst-case corners), L = 10 to 100 uH

| diode | S=0.9 | S=0.8 |
|---|---|---|
| germanium | 80 | 47 |
| copper oxide 0.2 cm2 | 56 | 18 |
| copper oxide 0.4 cm2 | 42 | 9 |

(of 750 combinations). This replaces the statement that no copper oxide design
passes at S=0.8: that came from stopping at 25 uH.

## Random parts
Each core, loop and driver drawn uniformly within the book's spreads, squareness
S to S+0.05. The best chain designs work in 99-100% of 100 random builds.

## Inhibit gate (A and not B)
B's loop goes through the gate core with its winding reversed (Ni turns). Each
input arrives through two chain stages; four more stages follow the gate. 24
input words including all four combinations.

| diode, S | design N0/N1/N2, L | Ni | corner margin | random builds working |
|---|---|---|---|---|
| germanium 0.9 | 22/31/6, 40 | 8 | 0.90 | 100% |
| cuox 0.2 cm2, 0.9 | 22/31/6, 40 | 8 | 0.83 | 100% |
| cuox 0.4 cm2, 0.9 | 22/24/6, 40 | 6 | 0.68 | 100% |
| germanium 0.8 | 22/31/6, 40 | 8 | 0.74 | 100% |
| cuox 0.2 cm2, 0.8 | 22/31/6, 60 | 8 | 0.78 | 100% |
| cuox 0.4 cm2, 0.8 | 38/31/6, 100 | 7 | 0.75 | 95% |

## What this assumes
* Parts vary only within the book's spreads for 1950s factory parts. Ours will
  probably vary more.
* Turns are exact; both inputs arrive on the same clock phase; no temperature.
* The gate drives one core. Fan-out of two or more is untested in a circuit.
* No model of the clock source; each driver is an ideal current pulse.

## How much part variation the inhibit gate stands (`chain margins`)
100 random builds per point; data in `sim/margins_results.txt`. Uniform spread,
one quantity widened, the rest at book spreads. Largest spread tried with at least
about 97% working, lowest of the three cases (germanium, cuox at S 0.9 and 0.8):

| quantity | book | allowed |
|---|---|---|
| core flux | +-8% | +-23% |
| threshold | +-19% | +-57% |
| switching constant | +-7% | +-44% (largest tried) |
| diode drop | +-15% | +-30% |
| drive current | +-11% | +-33% |
| loop resistance | +-43% | +-86% (largest tried) |
| inductance | +-15% | +-60% |
| disc knee voltage (cuox) | - | +-40% |
| disc area (cuox) | - | +-60% |
| disc capacitance (cuox) | - | +-80% (largest tried) |

All book-type quantities together: x1.5 the book spreads gives 98-99%, x2 89-92%,
x3 45-54%. Squareness (drawn from a 0.05 band above a floor): copper oxide at
S=0.9 design falls to 93% at a 0.75 floor and 10% at 0.7.

**100 builds cannot show that yield is high enough.** At 99% per gate, a machine
of 1000 gates would almost never work (0.99^1000 is about 0.004%). Parts will need
testing and sorting, and spreads held well inside these figures.

## Fan-out of two (`chain fanout`, `sim/fanout_results.txt`)
Gate output loop threads two receiving cores, each followed by four stages.
9 of 64 variants pass both corners for germanium and for cuox at S=0.9, 3 for
cuox at S=0.8. Examples (N1=31 N2=6): cuox S=0.9: N0=29, L=60, margin 0.91,
100 of 100 random builds; cuox S=0.8: N0=38, L=100, margin 1.00, 100 of 100.
These need more drive or inductance than the fan-out-one design.
