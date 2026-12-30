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
| clock strings: 52 (one per level), wire | 161 m | 161 m |

The diodes are the biggest part count (25,570); with the Cu2O discs of the 1890 version (material matrix: above their assumed rating) this is a main open risk. WINDING.md's older figures (2,950 cores, 200,000 turns) are superseded by this table; WINDING.md has not yet been rewritten.

## Placement and stack
* 30 plates (16 x 16, 14 mm pitch, 245 mm square, stacked at 14 mm: 449 mm with the end plates and rod ends). 4,873 of 7,680 slots used (63 percent).
* Logic: one column per level, 16 levels per plate group, 16 ranks per plate; the rank inside a level comes from 60 neighbour-mean sweeps, so a delay chain runs along a row. A level is one clock string, wired down its column.
* The register banks (cell, reader tree, readers) and the strobe ring and trees are on plates 19 and 20, in the middle of the stack, to shorten the long loops.
* **Loop lengths are not good:** median 205 mm, 90th percentile 513 mm, longest 1,241 mm; 1,655 loops are longer than 300 mm. A loop that long costs resistance and, more importantly, inductance (the demo loops had 70 uH); the simulated loop was a short one. The placer is a heuristic. Either a better placer (simulated annealing on the real loop length) or a longer-loop run of the whole-CPU analog simulation is needed before the layout is final.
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
