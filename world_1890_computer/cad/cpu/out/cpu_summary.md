# CPU build data (book turns: clock 29, output 31, data in 6, inhibit in 8, write 10)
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
* Turns: 336089 total: clock 141317, output 158534, data in 31188, inhibit in 5040, write 10.
* Winding operations (one winding on one core): 15816.
* Winding wire (8 mm per turn): 2689 m. Loop wire (estimated routes plus 65 mm per loop for the diode stack and leads): 878 m. Clock strings: see below.

## Clock strings and drivers (sim/src/clockdrv.rs: series-resistor driver, flip time about n x N0 x flux / (V - 8 V))
* Core flux 0.32 uWb (book core), N0 = 29 turns, clock 5.1 A-turns (45 units) = 0.176 A, rail 100 V, flat top 9 us.
* **At most 71 cores per series string** (0.8 of the volt-second limit). The 52 levels need **87 strings** (35 more than one per level): longest 70 cores, mean 56; string wire 190 m.
* Driver per string: series resistor 523 ohm, 18 W while on, about 3.5 W average (flat top about 11 us of a 56 us cycle); 87 strings: **301 W average from the rail**.
* **Energy-recovering alternative (`sdloop sinedrv`, sim/sinedrv_results.txt)**: one 17.9 kHz sine bus of 60 V peak feeds every string through its own choke Ls = 3.5 mH for up to 14 cores, falling by 36 uH per further core (2.0 mH for 56, 1.5 mH for 70; the whole-CPU analog run showed that Ls = 123 mH / cores overdrives short strings) and a rectifier disc; the choke returns its energy to the source in the reverse half-cycle. Strings of 28 to 70 cores flip completely in 19 to 21 us of the 28 us phase at peak currents 0.18 to 0.23 A; efficiency cores/source 0.82 to 0.86, about 21 mW per core: **102 W for this block instead of 301 W with series resistors**. Bus amplitude must hold within about 10 percent (at 48 V peak the current is 0.10 to 0.13 A, below the 0.176 A nominal). Loaded-flip law is an assumption (8 us per core at 5.1 At) and is not yet in the whole-CPU analog run.
* Energy the cores themselves need if every core flips every cycle (5.1 At x 0.32 uWb = 1.6 uJ each): 142 W for this block. The rest of the rail power is lost in the series resistors.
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
