# CPU build data (profile ferrite: Mg-Mn ferrite memory core z = 0.5, 2 cm2 Cu2O disc (matrix: WORKS OVER RATING); turns: clock 95, output 24, data in 4, inhibit in 6, write 10)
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
* Turns: 610253 total: clock 462935, output 122736, data in 20792, inhibit in 3780, write 10.
* Winding operations (one winding on one core): 15816.
* Winding wire (8 mm per turn): 4882 m. Loop wire (estimated routes plus 65 mm per loop for the diode stack and leads): 878 m. Clock strings: see below.

## Clock strings and drivers (sim/src/clockdrv.rs: series-resistor driver, flip time about n x N0 x flux / (V - 8 V))
* Core flux 2.304 uWb (Mg-Mn ferrite memory core z = 0.5, 2 cm2 Cu2O disc (matrix: WORKS OVER RATING)), N0 = 95 turns, clock 37.7 A-turns (45 units) = 0.397 A, rail 100 V, flat top 9 us.
* **At most 3 cores per series string** (0.8 of the volt-second limit). The 52 levels need **1639 strings** (1587 more than one per level): longest 3 cores, mean 3; string wire 288 m.
* Driver per string: series resistor 232 ohm, 40 W while on, about 7.8 W average (flat top about 11 us of a 56 us cycle); 1639 strings: **12776 W average from the rail**.
* Energy the cores themselves need if every core flips every cycle (37.7 At x 2.304 uWb = 86.9 uJ each): 7558 W for this block. The rest of the rail power is lost in the series resistors.
* Loop length (path plus 65 mm): median 121 mm, 90th percentile 289 mm, longest 1045 mm; loops longer than 300 mm: 491. Placement: annealing on the real loop length (see the placement section).
* Cores with more than two loops out: 0.

## Placement
Annealing on the real loop path length (3,000,000 moves of a core to a free or occupied slot in its level's column, 60 percent of them next to the mean position of its neighbours): total loop path 1125 m before, 542 m after.
4873 cores on 30 plates of 16 x 16 (14 mm pitch, 245 mm square), stacked at 14 mm: stack height about 423 mm. Register banks (cell + reader tree + readers) and the strobe ring and trees fill plates 19 to 20 in order (the middle of the stack). The logic uses one column per level, 16 levels per plate group, 16 ranks per plate (rank = position after 60 neighbour-mean sweeps), so a delay chain runs along a row from level to level. Slots used 4873 of 7680 (63 percent).

## Strobe trees (LD leaves, depth, ring stage feeding the root)
* level 16: 6 LD cores, depth 3, ring stage 12
* level 32: 33 LD cores, depth 6, ring stage 25
* level 48: 18 LD cores, depth 5, ring stage 42

## Checks
* Pruned netlist equals the full one on every tap and register input (50 x 64 random vectors).
* Receivers exactly one level above their senders (mod 50): 0 mismatches.
* Cores with more than two loops: 0.
