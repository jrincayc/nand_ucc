# CPU CAD: explicit build list, winding table, wire list and plate stack (2026-12-29)

First half of the "finish Hack-vN with full CAD" item (Joshua, 2026-12-29). Scope chosen: CPU plus memory and I/O. This page is the CPU. Memory, ROM rope, select matrix, line drivers, clock and rectifier boards and the rack are still to do (list at the end).

## What was built (`cad/cpu/`, standard-library Python plus CadQuery; the compiled netlist model stays Rust)
| step | file | result |
|---|---|---|
| 1. dump the physical netlist of the in-tick CPU (R5 memory read, one register cell per register, reader trees) | `netlist_sim/dump_cpu.sh` (new `NS_PHYS_OUT` in `main.rs`) | 4,513 cores, T = 50, K3 still passes |
| 2. explicit build list: prune, add cells, trees, strobe ring and trees; loops; windings; placement; wire list | `cad/cpu/gen_cpu.py` | `out/cpu_cores.csv`, `cpu_windings.csv`, `cpu_loops.csv`, `cpu_clock_strings.csv`, `summary.md`, `placement.json` |
| 3. solids: 30 plates, cores in the used slots, rack (two end plates, four rods) | `cad/cpu/cpu_cad.py` | `out/cpu_stack.step`, 245 x 245 x 449 mm |
| 4. map of the plates | `cad/cpu/plate_map.py` | `out/cpu_plate_map.svg` |
| 5. check the exported tables | `cad/cpu/verify_tables.py` | rebuilds the logic from `cpu_loops.csv` and `cpu_cores.csv` only; the 23 taps and 57 register inputs equal the netlist on 50 x 64 random vectors |

`BOOK=1 python3 gen_cpu.py` writes the same tables with the book turns (29, 31, 6, 8) instead of the demo turns (10, 12, 2, 3).

## The explicit count differs from the counted 4,914
**4,873 cores at T = 50 (demo build list).** Net 41 fewer than 4,914, but the parts moved both ways, so the earlier count was not right:
* **Fewer:** 24 logic cores pruned (each register has one cell, so only the first of its capture cores is needed; the others and their private cones were dead).
* **More, found by building it:** the register copies are real cores (94 reader cores, level 1 to 4), which the count left out; reader trees are balanced and may need a pass-through node (45 internal nodes); **the strobe ring has one stage per clock phase, so 50 stages at T = 50, not the 26 of the MDR CPU** (+24); strobe trees add 63 internal nodes for the 57 LD cores at the 3 strobe levels (16, 32, 48); the 20 input copies (memory data and reset) are cores of the CPU.
* Cell timing is only a clock phase inside the cell (the cell recirculates); everywhere else every receiver is exactly one level above its sender (0 mismatches, mod 50). No core has more than two loops out.

| kind | cores | | kind | cores |
|---|---|---|---|---|
| delay | 3,521 | | register cell Q, O, R, LD | 57 each |
| inhibit | 449 | | strobe ring | 50 |
| NOT | 67 | | reader tree nodes | 45 |
| OR | 302 | | strobe tree nodes | 63 |
| constant ONE | 34 | | register copy readers | 94 |
| input copies | 20 | | | |

## Loops, turns, diodes, wire
| | demo turns (10, 12, 2, 3) | book turns (29, 31, 6, 8) |
|---|---|---|
| loops (717 with two receivers, 4,397 with one; an inhibit winding always has its own loop) | 5,114 | 5,114 |
| diodes (5 per loop) | 25,570 | 25,570 |
| turns | 122,394 (clock 48,730, output 61,368, data in 10,396, inhibit in 1,890) | 336,089 |
| winding operations | 15,816 | 15,816 |
| winding wire at 8 mm per turn | 979 m | 2,689 m |
| loop wire (route estimate + 65 mm per loop) | 1,461 m | 1,461 m |
| clock strings: 87 (book) or 372 (demo core), wire | 190 m (book) | see cpu_summary.md |

The diodes are the biggest part count (25,570); with the Cu2O discs of the 1890 version (material matrix: above their assumed rating) this is a main open risk. WINDING.md's older figures (2,950 cores, 200,000 turns) are superseded by this table; WINDING.md has not yet been rewritten.

## Placement and stack
* 30 plates (16 x 16, 14 mm pitch, 245 mm square, stacked at 14 mm: 449 mm with the end plates and rod ends). 4,873 of 7,680 slots used (63 percent).
* Logic: one column per level, 16 levels per plate group, 16 ranks per plate; positions then come from simulated annealing on the real loop wire length (see "Placer and clock strings, 2026-12-30"). A level is split into series strings of at most NMAX cores.
* The register banks (cell, reader tree, readers) and the strobe ring and trees are on plates 19 and 20, in the middle of the stack, to shorten the long loops.
* **Loop lengths (after annealing, book profile):** total loop path 1,125 m -> 542 m; median 121 mm, 90th percentile 289 mm, longest 1,045 mm, 491 loops over 300 mm (before: median 205, p90 513, longest 1,241, 1,655 over 300). The long tail is plate-to-plate: register-copy leaves (RDR on the bank plates 19 and 20) feeding low-level logic on other plates, and the level jumps 15 to 16, 31 to 32 and 47 to 48 between plate groups. The stack is 449 mm tall, so a 1 m loop is two plate crossings plus a run. An analog run with long-loop resistance is in ANALOG.md (run_longloop.sh).
* Not modelled in the solids: wires, diodes, windings, clock drivers, connectors. They are in the CSV tables.

## Checks
1. Pruning does not change the function (50 x 64 random vectors against the unpruned netlist).
2. Structure: receivers one level above senders (0 mismatches), no core with more than two loops (0).
3. The exported tables alone reproduce every tap and register input (`verify_tables.py`).
4. `netlist_sim` still passes K3 with the dump option (7,979 ticks, RAM and ARM log equal).
5. CAD: plate and core are the documented parts of `cad/parts` (valid solids, core does not intersect its pocket).

## Not done (for the CPU CAD)
* The explicit netlist was not simulated at the analog level: the new cores (cell, reader trees, 50-stage ring, strobe trees) and long loops are outside the whole-CPU analog run. The 50-stage ring at the 45-unit clock is a 26-stage result stretched to 50 stages.
* Leaf readers with a single consumer could be removed (a parent loop could feed the consumer directly): up to about 48 cores.
* The MDR CPU (3,853 counted) is not generated; `dump_cpu.sh` takes another netlist base, but the MDR extras (gate, wait logic) are untested here.
* Memory side: RAM, ROM rope, select matrix, line drivers, clock and rectifier boards, rack for the whole machine, tape machine levers, ratchet and spools.


## Placer and clock strings, 2026-12-30

**Clock strings were the bigger problem.** `sdloop clockdrv` (sim/src/clockdrv.rs) drives a series string of NC simultaneously flipping cores from a rail V through a series resistor. The cores need N0 x flux x NC volt-seconds, so the number of cores in one string is limited by the flat top of the pulse, not by inductance alone:

| core | rail | max cores per string (flat top about 9 us) |
|---|---|---|
| demo ribbon core (flux 4.6 uWb, 10 turns) | 100 V | about 14 to 18 |
| demo core | 200 V (380 ohm) | about 30 |
| book core (0.32 uWb, 29 turns, 0.176 A) | 100 V | about 70 to 100 (50 V fails) |

`gen_cpu.py` now splits each level into strings of at most NMAX = floor(0.8 x 9 us x (V - 8 V) / (N0 x flux)) cores (env `VRAIL`, `NMAX` override), in plate-column order, and writes `*_clock_strings.csv` (string, level, phase, cores, turns, wire length, members).

| profile | strings (CPU) | cores per string | wire | rail power (series-resistor drivers, average) | core switching energy alone |
|---|---|---|---|---|---|
| book core (1890 reference, `BOOK=1`) | 87 | 56 mean, 70 max | 190 m | 301 W | 142 W |
| demo core | 372 | 13 mean, 14 max | 209 m | 3.7 kW | 2.0 kW |

The whole machine (13,380 cores) at the book profile is therefore of order 0.3 kW switching energy plus resistor loss of the same size; the driver is the series resistor of 523 ohm (18 W while on, flat top about 11 us of a 56 us cycle). An energy-recovering sine drive (CLOCK.md, series choke and capacitor) would remove most of the resistor loss, but it was designed there for 20 to 40 cores per string and has not been re-run for these strings. **The book profile is the one that describes 1890 cores; the demo profile only matches the Metglas-class cores of the rung-1 simulations.**

**Placer.** Simulated annealing (`ITER` moves, default 400,000; 60 percent are guided moves toward the mean position of wired neighbours; cost is the real sum of loop paths) replaced the neighbour-mean heuristic, for CPU, memsel and memout. Results are in the CPU_CAD loop-length bullet above and in MEMORY_CAD.md.

**Analog check of long loops:** `netlist_sim/run_longloop.sh` repeats the whole-CPU analog run with loop resistance raised (NS_AKR) as a bound for 1 m loops; results are in ANALOG.md.

**Clock drive update (2026-12-30):** with series resistors the CPU clock takes about 301 W; the sine bus with a choke per string (CLOCK.md, last section; `sdloop sinedrv`) takes about 102 W (21 mW per core, efficiency 0.8 to 0.86), strings of 28 to 70 cores flip completely in 19 to 21 us of the 28 us phase. The generator summary prints both. Open: loop-level check, bus amplitude within 10 percent.
**Whole-CPU analog run with the sine drive (CLOCK.md, last section):** book core with the scaled loop: the sine clock at 60 V peak (chokes 3.5 mH down to 1.5 mH) passes the slow corner with 0 wrong reads and weakest ONE 1.00 on 4 sampled K1 ticks; minus 20 percent amplitude fails; fast and random builds show the same wrong reads as an ideal clock pulse, so the margin problem there belongs to the scaled book loop. **The 1890 loop needs a rectifier that drops about 0.24 V at 0.15 A (about 1/14 of five silicon diodes); no diode in the material matrix does that: open.**

**Profile caveat (2026-12-30, CORE_PATHS.md):** the book profile (0.32 uWb cores) is not covered by the material matrix; the matrix-supported designs have 5 to 100 times more flux and need 1 to 24 kW of clock power and strings of 3 to 15 cores. Counts of cores, loops, diodes and plates stand; turns, wire, strings and power depend on the profile.
