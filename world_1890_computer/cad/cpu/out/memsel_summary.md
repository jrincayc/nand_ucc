# CPU build data (book turns: clock 29, output 31, data in 6, inhibit in 8, write 10)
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
* Turns: 86075 total: clock 32770, output 42067, data in 7566, inhibit in 3672, write 0.
* Winding operations (one winding on one core): 4207.
* Winding wire (8 mm per turn): 689 m. Loop wire (estimated routes plus 65 mm per loop for the diode stack and leads): 210 m. Clock strings: see below.

## Clock strings and drivers (sim/src/clockdrv.rs: series-resistor driver, flip time about n x N0 x flux / (V - 8 V))
* Core flux 0.32 uWb (book core), N0 = 29 turns, clock 5.1 A-turns (45 units) = 0.176 A, rail 100 V, flat top 9 us.
* **At most 71 cores per series string** (0.8 of the volt-second limit). The 8 levels need **20 strings** (12 more than one per level): longest 64 cores, mean 56; string wire 88 m.
* Driver per string: series resistor 523 ohm, 18 W while on, about 3.5 W average (flat top about 11 us of a 56 us cycle); 20 strings: **69 W average from the rail**.
* **Energy-recovering alternative (`sdloop sinedrv`, sim/sinedrv_results.txt)**: one 17.9 kHz sine bus of 60 V peak feeds every string through its own choke Ls = 3.5 mH for up to 14 cores, falling by 36 uH per further core (2.0 mH for 56, 1.5 mH for 70; the whole-CPU analog run showed that Ls = 123 mH / cores overdrives short strings) and a rectifier disc; the choke returns its energy to the source in the reverse half-cycle. Strings of 28 to 70 cores flip completely in 19 to 21 us of the 28 us phase at peak currents 0.18 to 0.23 A; efficiency cores/source 0.82 to 0.86, about 21 mW per core: **24 W for this block instead of 69 W with series resistors**. Bus amplitude must hold within about 10 percent (at 48 V peak the current is 0.10 to 0.13 A, below the 0.176 A nominal). Loaded-flip law is an assumption (8 us per core at 5.1 At) and is not yet in the whole-CPU analog run.
* Energy the cores themselves need if every core flips every cycle (5.1 At x 0.32 uWb = 1.6 uJ each): 33 W for this block. The rest of the rail power is lost in the series resistors.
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
