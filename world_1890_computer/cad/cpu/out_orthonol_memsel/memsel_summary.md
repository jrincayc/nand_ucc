# CPU build data (profile orthonol: Orthonol 12.7 um tape core, ONE 4 cm2 Cu2O disc per loop; clock 6.3 At, 16 turns at 0.39 A (whole-CPU analog run, CORE_PATHS.md; the matrix value 4.368 At fails there); turns: clock 16, output 12, data in 2, inhibit in 3, write 10)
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
* Loops: 1357 (404 with two receivers, 953 with one); diodes 1357 (1 per loop).
* Turns: 38263 total: clock 18080, output 16284, data in 2522, inhibit in 1377, write 0.
* Winding operations (one winding on one core): 4207.
* Winding wire (8 mm per turn): 306 m. Loop wire (estimated routes plus 65 mm per loop for the diode stack and leads): 210 m. Clock strings: see below.

## Clock strings and drivers (sim/src/clockdrv.rs: series-resistor driver, flip time about n x N0 x flux / (V - 8 V))
* Core flux 4.608 uWb (Orthonol 12.7 um tape core, ONE 4 cm2 Cu2O disc per loop; clock 6.3 At, 16 turns at 0.39 A (whole-CPU analog run, CORE_PATHS.md; the matrix value 4.368 At fails there)), N0 = 16 turns, clock 6.3 A-turns (45 units) = 0.394 A, rail 100 V, flat top 9 us.
* **At most 8 cores per series string** (0.8 of the volt-second limit). The 8 levels need **144 strings** (136 more than one per level): longest 8 cores, mean 8; string wire 90 m.
* Driver per string: series resistor 234 ohm, 39 W while on, about 7.7 W average (flat top about 11 us of a 56 us cycle); 144 strings: **1114 W average from the rail**.
* Energy the cores themselves need if every core flips every cycle (6.3 At x 4.608 uWb = 29.0 uJ each): 586 W for this block. The rest of the rail power is lost in the series resistors.
* Loop length (path plus 65 mm): median 121 mm, 90th percentile 233 mm, longest 625 mm; loops longer than 300 mm: 46. Placement: annealing on the real loop length (see the placement section).
* Cores with more than two loops out: 0.

## Placement
Annealing on the real loop path length (800,000 moves of a core to a free or occupied slot in its level's column, 60 percent of them next to the mean position of its neighbours): total loop path 461 m before, 95 m after.
1130 cores on 5 plates of 16 x 16 (14 mm pitch, 245 mm square), stacked at 14 mm: stack height about 73 mm. Cores fill the plates in (level, rank) order (small block). Slots used 1130 of 1280 (88 percent).

## Strobe trees (LD leaves, depth, ring stage feeding the root)

## Checks
* Pruned netlist equals the full one on every tap and register input (50 x 64 random vectors).
* Receivers exactly one level above their senders (mod 1000000): 0 mismatches.
* Cores with more than two loops: 0.
