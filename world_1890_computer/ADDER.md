# One-bit full adder from inhibit and OR cores

Simulated with `sim/` (`sdloop chain adder`, `adder2`, `adder3`, `adder4`, `adder5`; outputs in `sim/adder*_results.txt`).
Same circuit model as GATES.md. Test: 24 input words (all 8 patterns, shuffled), Sum and Cout read at the same clock depth, slow and fast corners, then random builds.

## Logic

- XOR(a,b) = OR(a>b, b>a), where a>b is "a and not b" (inhibit gate).
- AND(a,b) = a > (a>b).
- Sum = XOR(XOR(a,b), c). Cout = OR(AND(a,b), AND(c, XOR(a,b))).
- Core count in the shared form: 9 gates, plus delay (pass) cores so every gate sees inputs of equal clock depth. Depth is 5 phases. See `ADDER_LOGIC.svg` (blue = inhibit, yellow = OR, grey = delay, red dashed = winding wound against the signal).

## Result 1: sharing signals (fan-out 2-3 inside the circuit) did NOT work

With fan-out loops (one loop, one winding per receiver) the adder fails in simulation.

- Best margin over 324 combinations of N0, N1, N2, L, inhibit turns and fan-out turn scaling: about 0.29 (germanium) and 0.29 (copper oxide, 0.2 cm2). Needed: above 0.5. No combination passed.
- Probing each core (`adder3`): the first bad core is A^B, an OR with fan-out 2, whose output fires falsely in the fast corner (ZERO 1.0). That wrongly inhibits both depth-3 gates. Fan-out-3 loops also carry about 0.4 ZERO noise.
- Per-winding coordinate descent over all turn counts (`adder4`) stalled at margin 0.000 (flat objective), so it does not show that no tuning exists. A better search objective is open.
- Caveat: single-gate fan-out 2 worked at the same turns (fanout_results.txt) when the receivers were plain chain cores. The failure appears when the fan-out source is a gate whose own ZERO is not clean.

## Result 2: copying the sub-circuit for each user (no fan-out) DOES work

Every signal that would fan out is rebuilt, so every loop has exactly one receiver, as in the verified single gates. `ADDER_BUILD.svg`.

- 49 cores: 19 input cores (each input bit is written into several cores), 13 delay cores, 17 gates. Depth 5.
- Same turns for every gate: N0=29, N1=31, N2=6, inhibit turns 10, L=60 uH, S=0.9.
- Corner margin: germanium 0.787, copper oxide 0.2 cm2 0.675.
- Random builds at book spreads: 30 of 30 (both diodes).
- Random builds at 1.5 times the book spreads: 28 of 30 (germanium), 29 of 30 (copper oxide).

So the adder costs roughly 5 times as many cores as the 9-gate logic suggests, but needs no new gate design.

## Open

- A better optimiser (smooth objective, per-gate margins) might find a fan-out design with fewer cores.
- Single 30-build yields are small samples; 1000-gate yields need the sorting limits in GATES.md.
- Not modelled: clock skew, temperature, aging, wire resistance between cores.
