# Memory-side CAD and the whole-machine layout (2026-12-29)

Second half of "finish Hack-vN with full CAD" (CPU half: CPU_CAD.md). Scope chosen earlier: CPU plus memory and I/O. This page: the address decode and read-out core networks, the ROM rope, the RAM, the line-driver and clock boards, and the rack layout; plus the one-plate output tool. Tape machine: TAPE_MACHINE.md and `cad/tape`.

## New in `cad/`
| file | what |
|---|---|
| `netlist_sim/src/main.rs` | `NS_MEMDUMP=<dir>` with `NS_MEMCORES=1` writes `memsel.phys.txt` and `memout.phys.txt`, the physical netlists of the decode and read-out cores (same dump format as the CPU) |
| `cpu/gen_cpu.py` | now also builds combinational blocks (`PFX=memsel LAYOUT=pack python3 gen_cpu.py /tmp/memsel.phys.txt`), output files carry the prefix |
| `mem/gen_mem.py` | ROM rope plates, discs, rope threading list, RAM plates and wires, driver and clock lists, assembly envelope |
| `mem/mem_cad.py` | solids: ROM stack with disc boards, RAM stack, memsel and memout stacks, line-driver board, clock-driver board, assembly envelope (STEP) |
| `plate_out.py` | **one plate of any part**: STEP and STL, slot list, windings, loops, SVG; see below |

## One plate
`python3 cad/plate_out.py PART PLATE [--bare] [--discs] [--outdir DIR]`, PART = `cpu | memsel | memout | rom | ram`. It writes `PART_plateNN.step`, `.stl`, `.csv` and `.svg` into `cad/plates/`. `--bare` is the plate without cores (for drilling), `--discs` adds the disc board of a ROM plate. The CSV lists every core of the plate (slot, kind, level, turns) and, for the CPU, memsel and memout, every winding of every core on it and every loop that starts or ends there, with plate and slot of the other end. For a ROM plate it lists the 256 disc lines and the 16 rope wires of that group with their threaded slots; for a RAM plate the windings of each core. Tested on cpu 0 (bare) and 19, memsel 2, memout 1, rom 3 with discs, ram 0 and 3; a bad plate number gives the valid range. The files are made on demand and not kept in the repository (the STL of one plate is 13 MB).

## What is in the memory-side model
| block | cores | plates | turns | note |
|---|---|---|---|---|
| address decode (memsel) | 1,130 | 5 | 31,483 | 1,357 loops, 6,785 diodes (5 per loop); 8 clock strings |
| read-out (memout) | 600 | 3 | 14,960 | 600 loops, 3,000 diodes; 8 clock strings |
| ROM rope (R5) | 4,096 rope + 256 S0 | 16 + 1 | 17,758 incl. rope threading | 4,096 Cu2O discs of 0.5 to 1 cm2 on 16 disc boards; 22 mm plate pitch |
| RAM (word-organised, anticoincidence select) | 256 select + 2,048 memory + 40 sense chain | 1 + 8 + 1 | 16,960 | no discs (RAM_LSM.md) |
| line-driver board | 240 power stages (placeholders) | | | RAM 48 (row 16, column 16, information 16), ROM select 128, ROM restore 64 |
| clock board | 70 drivers (placeholders) | | | CPU 52, memsel 8, memout 8, ROM S0 1, RAM sense 1 |

* **ROM map:** word (r, c) of the 64 x 64 select matrix goes to plate g = c / 4, slot (r / 4, 4 (r mod 4) + c mod 4); the word number comes from `rom_word` in netlist_sim (checked to be a bijection onto the 4,096 words). Row lines are 64 vertical bars through all 16 plates, column lines 4 per plate.
* **Rope threading** (`mem/out/rope_threading.csv`): 256 sense wires, one per (group, bit), each a serpentine over its plate (3.7 m, 956 m in all), threaded through the cores whose bit is 1. With the sample image (the shop mock `SHOP9.prog.txt`, **not final firmware**) there are 4,446 needle passes, at most 142 cores per wire; ROM.md's limit is 255 cores per wire, so a full 8 KiB image with 45 percent ones (about 128 per wire on average) is inside it but a dense word column would not be: check `max` for every real image.
* **RAM:** the word loop is the vertical thread through the 8 cores at the same (x, y); sense lines and information lines are serpentines over a plane (3.6 m each); the bias winding is one 5-turn line through all 256 select cores. 220 m of wire in all.
* **Counts, whole machine (cores):** CPU 4,873 + memsel 1,130 + memout 600 + ROM 4,352 + RAM 2,344 = **13,299**, plus about 80 for the tape reader and punch ports = about 13,380 (the earlier estimate was 13,830). Loop diodes: 25,570 + 6,785 + 3,000 = 35,355, plus 4,096 Cu2O select discs.

## Rack and floor plan (`mem/out/assembly.csv`, `assembly_envelope.step`: boxes only)
Two rows of stacks (CPU, memsel, memout; ROM, RAM) and a third row of boards (line drivers 480 x 300 mm, clock drivers 600 x 700 mm), 60 mm between parts: **about 855 x 1,310 mm floor, tallest stack 451 mm (CPU)**. Each stack has its own rack (end plates and four rods, as in the CPU stack). The tape machine and the power supplies are not placed.

## Problems and what is not done
1. **Clock strings are long**: the CPU's 52 strings average 94 cores (the busiest level 149), memsel 141 per string, against the 20 to 40 cores per string of CLOCK.md. The string inductance, resistance and the 0.51 A at 10 turns per core were not simulated for 100 to 150 cores in series (the whole-CPU analog run gave each level its own amplitude spread, not a real string).
2. **Loops in memsel and memout are long** (median 429 mm and 345 mm in the packed layout, longest 905 mm): the placer is the neighbour-mean heuristic, and for these blocks the plates are filled in level order. Same open item as the CPU.
3. The power stages (240 line drivers, 70 clock drivers) are placeholder boxes with sizes, not designs. The 0.5 to 0.85 A Cu2O select pulses stay gated by the Cu2O experiment.
4. The S0 cores are in logic-size cases in the model; the real S0 flux is 0.029 of a logic core (a much smaller core).
5. ROM image is a sample. The threading list must be regenerated from the final firmware.
6. Not modelled in solids: wires, diodes, windings, connectors, the tape machine and supplies.

Checks: the dump option only writes files; K1 (26,475 ticks) and K5fast (220,127 ticks) still PASS with `NS_MEMCORES=1 NS_MEMTEST=1 NS_RAM=256`, with and without `NS_MEMDUMP`. (K3 reports a RAM difference under `NS_MEMCORES` at 256 B RAM, with or without the dump; it is not one of the README's memory-core kernels.) The memsel and memout wire lists have not been re-verified against the netlist the way `verify_tables.py` does for the CPU (that script is CPU-only); the pruned cores (1,141 to 1,130 in memsel) were checked by the same random-vector test inside `gen_cpu.py`.
