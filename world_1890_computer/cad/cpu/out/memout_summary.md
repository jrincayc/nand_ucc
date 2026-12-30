# CPU build data (book turns: clock 29, output 31, data in 6, inhibit in 8, write 10)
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
* Turns: 41264 total: clock 17400, output 18600, data in 5136, inhibit in 128, write 0.
* Winding operations (one winding on one core): 2072.
* Winding wire (8 mm per turn): 330 m. Loop wire (estimated routes plus 65 mm per loop for the diode stack and leads): 66 m. Clock strings: see below.

## Clock strings and drivers (sim/src/clockdrv.rs: series-resistor driver, flip time about n x N0 x flux / (V - 8 V))
* Core flux 0.32 uWb (book core), N0 = 29 turns, clock 5.1 A-turns (45 units) = 0.176 A, rail 100 V, flat top 9 us.
* **At most 71 cores per series string** (0.8 of the volt-second limit). The 8 levels need **13 strings** (5 more than one per level): longest 69 cores, mean 46; string wire 45 m.
* Driver per string: series resistor 523 ohm, 18 W while on, about 3.5 W average (flat top about 11 us of a 56 us cycle); 13 strings: **45 W average from the rail**.
* **Energy-recovering alternative (`sdloop sinedrv`, sim/sinedrv_results.txt)**: one 17.9 kHz sine bus of 60 V peak feeds every string through its own choke Ls = 3.5 mH for up to 14 cores, falling by 36 uH per further core (2.0 mH for 56, 1.5 mH for 70; the whole-CPU analog run showed that Ls = 123 mH / cores overdrives short strings) and a rectifier disc; the choke returns its energy to the source in the reverse half-cycle. Strings of 28 to 70 cores flip completely in 19 to 21 us of the 28 us phase at peak currents 0.18 to 0.23 A; efficiency cores/source 0.82 to 0.86, about 21 mW per core: **13 W for this block instead of 45 W with series resistors**. Bus amplitude must hold within about 10 percent (at 48 V peak the current is 0.10 to 0.13 A, below the 0.176 A nominal). Loaded-flip law is an assumption (8 us per core at 5.1 At) and is not yet in the whole-CPU analog run.
* Energy the cores themselves need if every core flips every cycle (5.1 At x 0.32 uWb = 1.6 uJ each): 17 W for this block. The rest of the rail power is lost in the series resistors.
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
