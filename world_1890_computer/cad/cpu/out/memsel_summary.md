# CPU build data (demo turns: clock 10, output 12, data in 2, inhibit in 3, write 10)
Source: physical netlist dump `memsel.phys.txt`, combinational block, no registers.

## Cores
| kind | count |
|---|---|
| INH | 365 |
| DLY | 308 |
| OR | 179 |
| INP | 136 |
| NOT | 94 |
| ONE | 48 |
| **total** | **1130** |

Counted before (STROBE_GATE.md): 4,914 at T = 50. The explicit build differs for these reasons: pruned capture cores and cones (1005 -> 994 logic cores), register copies are real cores (+0 leaf readers, which the count omitted), balanced reader trees (0 internal nodes), the strobe ring has one stage per clock phase (0, not 26), strobe trees 0 internal nodes for 0 LD cores at 0 strobe levels, input copies 136.

## Loops, turns, diodes, wire
* Loops: 1357 (404 with two receivers, 953 with one); diodes 6785 (5 per loop).
* Turns: 31483 total: clock 11300, output 16284, data in 2522, inhibit in 1377, write 0.
* Winding operations (one winding on one core): 4207.
* Winding wire (8 mm per turn): 252 m. Loop wire (estimated routes plus 65 mm per loop for the diode stack and leads): 576 m. Clock strings (8 strings, one per level): 17 m.
* Loop length (path plus 65 mm): median 429 mm, 90th percentile 653 mm, longest 905 mm; loops longer than 300 mm: 994. Placement is a neighbour-mean heuristic, not optimised: a better placer would shorten the long tail.
* Cores with more than two loops out: 0.

## Placement
1130 cores on 5 plates of 16 x 16 (14 mm pitch, 245 mm square), stacked at 14 mm: stack height about 73 mm. Cores fill the plates in (level, rank) order (small block). Slots used 1130 of 1280 (88 percent).

## Strobe trees (LD leaves, depth, ring stage feeding the root)

## Checks
* Pruned netlist equals the full one on every tap and register input (50 x 64 random vectors).
* Receivers exactly one level above their senders (mod 1000000): 0 mismatches.
* Cores with more than two loops: 0.
