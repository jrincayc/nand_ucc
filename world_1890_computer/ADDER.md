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

## Optimiser attempt (adder6)

Coordinate descent on 20 windings (all fan-out loops and inhibit windings) with a smoother objective: the worst per-core margin over every core, both corners (`sdloop chain adder6`). Result for germanium: worst-core margin went from -0.06 to 0.007 in the first sweep, and the run was stopped after about 35 minutes (each evaluation simulates every core separately, about 15 minutes per sweep). It was not converging toward 0.5. Treat turn-count tuning alone as not enough: the fan-out-source gates (especially the OR A^B) likely need a structural change (for example a buffer core after each fan-out source, or fan-out only from plain delay cores).

## Result 3: shared adder with buffer cores and fan-out limited to 2 DOES work

(`sdloop chain adder7`, `adder8`; `sim/adder7*_results.txt`; diagram `ADDER_BUFFERED.svg`.)

Probing the plain buffered version (`adder8`) showed two causes of failure: fast-corner ZERO noise builds up from stage to stage (0.09 at A>B, 0.55 at A^B'), and the gate fed by a fan-out-3 loop (C>x) fires weakly (fast ONE 0.24), so the gate it should inhibit (Cx) misfires. Fix:

- every loop has at most 2 receivers: inputs A and Cin are each written into two input cores (cheap);
- each shared gate output (A>B, A^B, C>x) first drives a one-receiver buffer core, and the buffer does the fan-out.

36 cores, depth 8 (vs 49 cores, depth 5 for the copy version, 9 gates in the logic). Turns: N1=31, N2=6, inhibit 8, no fan-out turn scaling, L=60 uH, S=0.9.

| Diode | N0 | Corner margin | Random builds, book spreads | Random builds, 1.5x book spreads |
|---|---|---|---|---|
| Germanium | 26 | 0.77 | 30 of 30 | 27 of 30 |
| Copper oxide 0.2 cm2 | 26 | 0.67 | 30 of 30 | 27 of 30 |

Not all settings work: 7 of 12 pass for each diode in the second grid (N0 22/26/29, L 40/60, Ni 6/8); L=40 and Ni=10 were worse. The first grid (N0 29/38, L 60/100) passed only for copper oxide at N0=29, Ni=8 (0.65). It costs 3 extra clock phases of latency and 13 fewer cores than the copy version. 30 builds is a small sample.

## Open

- Fewer cores still: the buffers and delay cores are most of the 36.
- Single 30-build yields are small samples; 1000-gate yields need the sorting limits in GATES.md.
- Not modelled: clock skew, temperature, aging, wire resistance between cores.
