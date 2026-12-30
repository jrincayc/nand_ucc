# CPU build data (profile ferrite: Mg-Mn ferrite memory core z = 0.5, 2 cm2 Cu2O disc (matrix: WORKS OVER RATING); turns: clock 95, output 24, data in 4, inhibit in 6, write 10)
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
* Turns: 74920 total: clock 57000, output 14400, data in 3424, inhibit in 96, write 0.
* Winding operations (one winding on one core): 2072.
* Winding wire (8 mm per turn): 599 m. Loop wire (estimated routes plus 65 mm per loop for the diode stack and leads): 66 m. Clock strings: see below.

## Clock strings and drivers (sim/src/clockdrv.rs: series-resistor driver, flip time about n x N0 x flux / (V - 8 V))
* Core flux 2.304 uWb (Mg-Mn ferrite memory core z = 0.5, 2 cm2 Cu2O disc (matrix: WORKS OVER RATING)), N0 = 95 turns, clock 37.7 A-turns (45 units) = 0.397 A, rail 100 V, flat top 9 us.
* **At most 3 cores per series string** (0.8 of the volt-second limit). The 8 levels need **203 strings** (195 more than one per level): longest 3 cores, mean 3; string wire 49 m.
* Driver per string: series resistor 232 ohm, 40 W while on, about 7.8 W average (flat top about 11 us of a 56 us cycle); 203 strings: **1582 W average from the rail**.
* Energy the cores themselves need if every core flips every cycle (37.7 At x 2.304 uWb = 86.9 uJ each): 931 W for this block. The rest of the rail power is lost in the series resistors.
* Loop length (path plus 65 mm): median 93 mm, 90th percentile 149 mm, longest 457 mm; loops longer than 300 mm: 4. Placement: annealing on the real loop length (see the placement section).
* Cores with more than two loops out: 0.

## Placement
Annealing on the real loop path length (800,000 moves of a core to a free or occupied slot in its level's column, 60 percent of them next to the mean position of its neighbours): total loop path 176 m before, 25 m after.
600 cores on 3 plates of 16 x 16 (14 mm pitch, 245 mm square), stacked at 14 mm: stack height about 45 mm. Cores fill the plates in (level, rank) order (small block). Slots used 600 of 768 (78 percent).

## Strobe trees (LD leaves, depth, ring stage feeding the root)

## Checks
* Pruned netlist equals the full one on every tap and register input (50 x 64 random vectors).
* Receivers exactly one level above their senders (mod 1000000): 0 mismatches.
* Cores with more than two loops: 0.
