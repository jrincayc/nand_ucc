# Native inhibit/OR mapping of the CPU

Replaces the NAND-based mapping of COUNT.md. Tool: `sim/src/nativemap.rs`, run as
`sdloop chain native <netlist> [max_cost]`. Results: `sim/native_results.txt`.

## Method
1. Parse the NAND/DFF netlist (same files as COUNT.md) into a DAG.
2. Library: for every function of up to 4 leaf variables, the cheapest tree of 2-input cores
   inh(a,b) = a AND NOT b and OR(a,b). Leaves are free in positive polarity; a negative leaf costs
   one NOT core (NOT x = inh(ONE, x)). Library size 10,772 of 65,536 functions at cost <= 6 cores
   (raising the cap to 8 changed nothing).
3. Cut enumeration (k = 2, 3, 4 leaves, 10 cuts per node), cut choice by area flow plus weight w times
   arrival level (w = 0 to 40).
4. The chosen cones are expanded into a flat core netlist, with NOT cores shared per signal.
5. Check: the core netlist is run against the NAND netlist on 12,800 random vectors per setting.
6. Balancing as in COUNT.md: every path padded to equal length with delay chains shared per source,
   register loops of equal even length T, fan-out <= 2 per core (buffers), constant-ONE cores shared
   by two NOT inputs.

Only 2-input inhibit/OR cores are used, so every gate is one the GATES.md simulation covers.
Cost is a tree cost per cone (no sharing inside a cone), so the count is an upper bound for the mapper.

## Results (best of the k = 2..4, w sweep)

| netlist | NAND mapping | native | T before | T native |
|---|---|---|---|---|
| Hack-vN (705 NAND + 52 DFF) | 10,761 | **4,555** (k=3, w=40) | 84 | **38** |
| ACC8 (1203 NAND + 62 DFF) | 15,673 | **6,701** (k=4, w=40) | 88 | **40** |

Hack-vN breakdown at the best point: logic gates 600, NOT 56, ONE 28, fan-out buffers 273,
delay 3,598 (1,049 from the 61 sources, 2,549 from internal cores).
ACC8: gates 1,065, NOT 208, ONE 104, buffers 542, delay 4,782.

Effect of the weight on depth (Hack-vN, k=3): w=0 gives 6,488 cores at T=56; w=40 gives 4,555 at T=38.
Shortening the critical path shrinks delay padding faster than it grows the logic, so depth-first
selection wins on total cores too.

## What it says
- Logic cores fell about 3× (1,847 before; 600 gates + 56 NOTs now), and delay cores fell from 8,071
  to 3,598 because the critical path shrank from 84 to 38 phases. Delay is still about 79% of the cores.
- A tick is T x 28 us: 1.06 ms (Hack-vN) versus 2.35 ms before, so about 940 ticks/s.
- Remaining delay is mostly operands that must wait for a long carry or address path. Ideas still open:
  a faster carry (lookahead) structure written for inhibit/OR, shorter register loops with hold circuits,
  a bit-serial datapath, DC-bias ONE.
- The mapping is generic. It does not know about muxes or adders as units; a hand-designed datapath
  (ADDER.md) should still beat it for the ALU.

## Caveats
- Library cost per cone is a tree, not a DAG; real sharing inside a cone would lower it a little.
- Fan-out buffers (273) are 6% of the count and come from the fan-out <= 2 rule; they were not optimised.
- Not counted: memory, clock network, I/O, tape reader (as in COUNT.md).
