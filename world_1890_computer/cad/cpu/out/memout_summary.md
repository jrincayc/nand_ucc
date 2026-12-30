# CPU build data (demo turns: clock 10, output 12, data in 2, inhibit in 3, write 10)
Source: physical netlist dump `memout.phys.txt`, combinational block, no registers.

## Cores
| kind | count |
|---|---|
| INP | 265 |
| OR | 256 |
| DLY | 63 |
| INH | 16 |
| **total** | **600** |

Counted before (STROBE_GATE.md): 4,914 at T = 50. The explicit build differs for these reasons: pruned capture cores and cones (335 -> 335 logic cores), register copies are real cores (+0 leaf readers, which the count omitted), balanced reader trees (0 internal nodes), the strobe ring has one stage per clock phase (0, not 26), strobe trees 0 internal nodes for 0 LD cores at 0 strobe levels, input copies 265.

## Loops, turns, diodes, wire
* Loops: 600 (15 with two receivers, 585 with one); diodes 3000 (5 per loop).
* Turns: 14960 total: clock 6000, output 7200, data in 1712, inhibit in 48, write 0.
* Winding operations (one winding on one core): 2072.
* Winding wire (8 mm per turn): 120 m. Loop wire (estimated routes plus 65 mm per loop for the diode stack and leads): 216 m. Clock strings (8 strings, one per level): 10 m.
* Loop length (path plus 65 mm): median 345 mm, 90th percentile 569 mm, longest 849 mm; loops longer than 300 mm: 362. Placement is a neighbour-mean heuristic, not optimised: a better placer would shorten the long tail.
* Cores with more than two loops out: 0.

## Placement
600 cores on 3 plates of 16 x 16 (14 mm pitch, 245 mm square), stacked at 14 mm: stack height about 45 mm. Cores fill the plates in (level, rank) order (small block). Slots used 600 of 768 (78 percent).

## Strobe trees (LD leaves, depth, ring stage feeding the root)

## Checks
* Pruned netlist equals the full one on every tap and register input (50 x 64 random vectors).
* Receivers exactly one level above their senders (mod 1000000): 0 mismatches.
* Cores with more than two loops: 0.
