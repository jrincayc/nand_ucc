# CAD of the core-memory hardware (CadQuery)

`python3 build_all.py` (needs `pip install cadquery`; about 2 minutes) writes STEP and STL into `out/`.

| File | What |
|---|---|
| `dims.py` | all dimensions; documented values and layout CHOICES are marked |
| `parts/core.py` | a core in its case: cup, lid and the tape ring (3 solids). 7.0 mm outside diameter, 4.0 mm hole, 2.5 mm high; tape ring r 2.48-2.62 mm, 1.59 mm wide |
| `parts/plate.py` | a 16 x 16 core plate, 245 x 245 x 3 mm, 14 mm pitch: pockets, clear holes, wire channels (rows on top, columns underneath), four rod holes |
| `build_all.py` | exports `core`, `plate`, `plate_with_cores` (STEP; STL for core and plate), and the stacks `ram_stack` and `rom_stack` (STEP only; their STL files would be 0.6 to 1 GB) |

## What is documented and what is a choice

Documented (WINDING.md, CORES.md): hole 4 mm, height 2.5 mm, mean magnetic path 16 mm (tape ring mean diameter 5.09 mm), tape 1/16 inch wide, 22 wraps of 1/4 mil tape.
Chosen here, not simulated or tested: case outside diameter 7.0 mm and wall thicknesses, 14 mm pitch, 3 mm plate, 14 mm between plates in a stack, plate material (not specified: wood, brass or an insulating board would all do). Wires, windings, diodes, drivers and the Cu2O discs are not modelled.

## Checks run

* Core: valid solid; the tape ring touches neither the cup nor the lid (zero intersection volume); tape volume 3.5 mm3.
* Plate: valid; a core in a pocket does not intersect the plate (zero volume); 256 pockets.

## Size from the model

| Stack | Plates | Cores | Bounding box |
|---|---|---|---|
| RAM | 9 (1 select plate + 8 bit planes) | 2,304 | 245 x 245 x 115 mm |
| ROM | 16 (one per sense group; word cores only) | 4,096 | 245 x 245 x 213 mm |

So the 8 KiB ROM and the 256 B RAM core planes together fit in about 0.25 m x 0.25 m x 0.33 m before wiring. The ROM's 256 sense cores, the 64 + 64 line drivers and the select matrix are not in the model. The core count of the whole machine (about 14,000) is mostly logic cores in the CPU and decode, which have no CAD yet.

## CPU (cad/cpu/)
`gen_cpu.py` (build list, winding table, wire list, placement), `cpu_cad.py` (plates, cores, rack; about 20 s), `plate_map.py`, `verify_tables.py`; outputs in `cpu/out/`. See ../CPU_CAD.md. The 4,873 cores are on 30 plates, 449 mm stack; wires and diodes are in the CSV tables, not in the solids.

## Memory side and one plate
`mem/gen_mem.py`, `mem/mem_cad.py` (ROM rope stack with disc boards, RAM stack, memsel and memout stacks, driver and clock boards, assembly envelope), `plate_out.py PART PLATE [--bare] [--discs]` for a single plate of any part (STEP, STL, CSV, SVG). See ../MEMORY_CAD.md.
