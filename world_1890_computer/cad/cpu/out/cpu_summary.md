# CPU build data (demo turns: clock 10, output 12, data in 2, inhibit in 3, write 10)
Source: physical netlist dump `cpu_phys.txt`, T = 50 levels, 57 registers.

## Cores
| kind | count |
|---|---|
| DLY | 3521 |
| INH | 449 |
| OR | 302 |
| RDR | 94 |
| NOT | 67 |
| STB | 63 |
| Q | 57 |
| O | 57 |
| R | 57 |
| LD | 57 |
| RING | 50 |
| TREE | 45 |
| ONE | 34 |
| INP | 20 |
| **total** | **4873** |

Counted before (STROBE_GATE.md): 4,914 at T = 50. The explicit build differs for these reasons: pruned capture cores and cones (4397 -> 4373 logic cores), register copies are real cores (+94 leaf readers, which the count omitted), balanced reader trees (45 internal nodes), the strobe ring has one stage per clock phase (50, not 26), strobe trees 63 internal nodes for 57 LD cores at 3 strobe levels, input copies 20.

## Loops, turns, diodes, wire
* Loops: 5114 (717 with two receivers, 4397 with one); diodes 25570 (5 per loop).
* Turns: 122394 total: clock 48730, output 61368, data in 10396, inhibit in 1890, write 10.
* Winding operations (one winding on one core): 15816.
* Winding wire (8 mm per turn): 979 m. Loop wire (estimated routes plus 65 mm per loop for the diode stack and leads): 1461 m. Clock strings (52 strings, one per level): 161 m.
* Loop length (path plus 65 mm): median 205 mm, 90th percentile 513 mm, longest 1241 mm; loops longer than 300 mm: 1655. Placement is a neighbour-mean heuristic, not optimised: a better placer would shorten the long tail.
* Cores with more than two loops out: 0.

## Placement
4873 cores on 30 plates of 16 x 16 (14 mm pitch, 245 mm square), stacked at 14 mm: stack height about 423 mm. Register banks (cell + reader tree + readers) and the strobe ring and trees fill plates 19 to 20 in order (the middle of the stack). The logic uses one column per level, 16 levels per plate group, 16 ranks per plate (rank = position after 60 neighbour-mean sweeps), so a delay chain runs along a row from level to level. Slots used 4873 of 7680 (63 percent).

## Strobe trees (LD leaves, depth, ring stage feeding the root)
* level 16: 6 LD cores, depth 3, ring stage 12
* level 32: 33 LD cores, depth 6, ring stage 25
* level 48: 18 LD cores, depth 5, ring stage 42

## Checks
* Pruned netlist equals the full one on every tap and register input (50 x 64 random vectors).
* Receivers exactly one level above their senders (mod 50): 0 mismatches.
* Cores with more than two loops: 0.
