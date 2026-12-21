# Heritable information: what the lathe pilot measured (2026-12-20, README step 115)

Question (LATHE_PILOT_SPEC.md section 1): do the prices in `speculation/least_s_fable.md` (1,000 bits per part geometry, about 1,170 per process plan, about 3,400 per part type with everything, about 60 lathe part types, about 600 part types in all, 2 x 10^6 bits total, range 5 x 10^5 to 10^7) survive a detailed design?

All sizes are LZMA2 raw bits (`tools/corpus_bits.py`, same method as `tools/measure.py`). Counting rule: one script with several sizes is one part type; standard hardware is not drawn or counted. **Figures marked (est.) are my estimates, not measurements.**

## 1. Measured size of this design (arm, rail car and lathe cell, as drawn)

| Kind | files | LZMA2 bits |
|---|---|---|
| part geometry (CadQuery, `cadquery/parts`) | 242 | 296,320 |
| specifications (`spec`) | 256 | 96,768 |
| process plans, terse, human (`plans`) | 259 | 98,928 |
| process plans, checkable (`plans_x`) | 292 | 249,032 |
| assembly scripts (placement, `cadquery/*.py`) | 26 | 265,352 |
| shared libraries (`cadquery/lib`) | 3 | 15,200 |
| wire schedule (`wires.txt`) | 1 | 6,744 |
| checking and viewing tools (swing, check, view, wire router) | 6 | 69,520 |
| everything above except the terse plans, as one stream | 826 | 945,728 |

Three totals, depending on what a replicator must carry:
- **Minimal** (geometry, terse plans, assembly, libraries, wires; no spec, no tools): **0.68 Mbit**, 2,820 bits per part type.
- **With checkable plans instead of terse** (what a machine can verify): **0.83 Mbit**, 3,440 per type.
- **Everything except the human plans and the checking tools** (adds the specs): **0.93 Mbit**, 3,840 per type.

The specs are largely redundant with geometry (they say in words what the script says), so I take 0.68 to 0.83 Mbit as the design's heritable size. The checking tools are design aids, not part of what a child needs to build; a child that wants to verify its own work would carry them (+0.07 Mbit).

## 2. Against the fable's prices

| Quantity | Fable | Measured | Verdict |
|---|---|---|---|
| Part types in the lathe cell | about 60 (census row "Lathe") | **242** (arm, car, stations and chip handling included; the lathe alone is about 110 in the draft list `PARTS.md`) | **4 times more**: automation parts (modules, contacts, brackets, wires) are not in the census |
| Geometry per part type | 1,000 | 1,224 (296,320 / 242) | fable 20 % low |
| Process plan per part type | about 1,170 | 380 terse, 1,030 checkable | fable inside the range |
| Everything per type, measured here without control code or computer | 3,400 (with them) | 2,820 to 3,840 | already at the fable's figure before control and computer |
| Assembly | not priced separately | 1,100 per type (265,352 / 242) | an assembly row the fable lacked |

Process plans are compiled into the tape the computer reads, so the tape is **not an extra cost on top of the plans**: it is the same information. Compiled into binary (5 bits per op, 12 bits per number; est.) the 292 checkable plans are 5,679 ops and 19,830 numbers: about 266,000 bits, about 33 KB, about 85 m of tape at 8 holes a row and 10 rows an inch. That agrees with the 249,000 bits of the compressed `plans_x`.

What is extra is the **handling control** (arm and car moves for each part: pick up, carry, load, unload; est. about 1,000 bits per part type) and the **fixed cost of the computer** (interpreter ROM about 100 kbit raw, netlist about 10 kbit, est.; see `SHOP_COMPUTER_NEEDS.md`).

## 3. Scaling to the whole replicator (all est.)

Per part type, design plus handling: **3.8 to 4.8 kbit** (2.8 to 3.8 measured + 1.0 estimated). Fixed: computer and ROM 0.1 to 0.2 Mbit.

| Part-type count | Basis | Total |
|---|---|---|
| 242 | this design alone, with handling and computer | 1.0 to 1.3 Mbit |
| 600 | the fable's census | **2.4 to 3.1 Mbit** |
| 2,400 | the census row scaled 4 times, as the lathe cell grew against its census row | 9 to 12 Mbit |

The fable's central value is 2 x 10^6 bits. At its own 600 types this design's prices give about 3 x 10^6: **1.5 times higher, inside the fable's range**. If the other machines grow against their census rows as the lathe cell did, the total reaches about 10^7, the top of the range. So the central value survives only if the other machines are simpler than the lathe cell, which is a guess; the lathe is probably the most automated machine of the set (the arm, the gear train and the chuck detent have no counterpart in a drill press). The part-type count, not the bits per type, is what moves the total.

## 4. What is not counted

- The other machines (shaper, drill press, mill and dividing head, grinder, heat treatment, scraping): only their requirements are in `MACHINES.md`.
- Power plant, dynamo, boiler: part types only in the census.
- The computer itself: core and diode manufacturing is counted as processes in `COMPUTER_MATERIALS_1890.md` (11 processes), not as bits.
- Stock hardware (screws, springs, terminals, lugs): not drawn. Est. +5 to 10 % (a guess).
- Real-world variance (the fable's multiplier of 3 to 10 for a real workshop; variant B).
- Structure shared between part types, which a compressor finds only partly: the single-stream figure is 5 % below the sum of the separate files, so the design is not very repetitive.

## 5. Sources

`tools/corpus_bits.py`, `tools/measure.py`, `MEASUREMENTS.md`, `PARTS.md`, `plans_x/`, `speculation/least_s_fable.md` (in the repository).
