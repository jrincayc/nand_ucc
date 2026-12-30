# Memory-side build data

ROM image: `SHOP9.prog.txt` (a sample: the shop mock, not final firmware). Cores: {'ROPE': 4096, 'S0': 256, 'SEL': 256, 'MEM': 2048, 'SENSE': 40}.

| part | cores | notes |
|---|---|---|
| ROM rope cores | 4096 | 16 plates (sense groups) of 16 x 16; word = (row r, column c) of the 64 x 64 select matrix, group = c / 4; word map equals `rom_word` in netlist_sim (bijection checked) |
| ROM S0 cores | 256 | one plate, 16 groups x 16 bits, 4 turns each |
| RAM select cores | 256 | plate 0; windings row 10, column 10, bias 5, output 8 |
| RAM memory cores | 2048 | plates 1 to 8, same (x, y) as the select core above them |
| RAM sense chain cores | 40 | plate 9, 8 chains of 5 |

* **Rope threading:** 256 sense wires (16 groups x 16 bits), 4446 needle passes through cores (ones in the image) of 65,536 bit positions (7 percent), most threaded wire passes 142 cores (limit from ROM.md: nu <= 255 -> OK). Each wire is a serpentine over its plate, 3734 mm; rope wire total 956 m.
* **ROM select:** 4,096 Cu2O discs (0.5 to 1 cm2) on 16 disc boards, one per rope plate, 8 mm above it (pitch 22 mm); row lines are 64 vertical bars through all 16 plates, column lines 4 per plate. `rom_discs.csv`.
* **RAM wires** (220 m, `ram_wires.csv`): word loops 256, row and column windings 32, bias 1, sense 8, information 16. Anticoincidence select: no discs (RAM_LSM.md).
* **Drivers:** 240 line drivers (RAM 48, ROM select 128, ROM restore 64); only the power stages are on the driver board, the decode cores are in the memsel block. **Clock:** 122 clock strings (one per level and block, plus the 256 ROM S0 cores and the 40 RAM sense-chain cores), each wanting a driver of about 0.5 A. Power stages and clock drivers are placeholders, not designs.

## Assembly envelope (boxes, mm)
| part | x | y | size x | size y | size z |
|---|---|---|---|---|---|
| CPU stack | 0 | 0 | 245 | 245 | 451 |
| memsel (address decode) stack | 305 | 0 | 245 | 245 | 101 |
| memout (read-out) stack | 610 | 0 | 245 | 245 | 73 |
| ROM rope stack (16 groups + S0 plate) | 0 | 305 | 245 | 245 | 405 |
| RAM stack (select, 8 planes, sense chains) | 305 | 305 | 245 | 245 | 171 |
| line-driver board | 0 | 610 | 480 | 300 | 60 |
| clock-driver board | 540 | 610 | 600 | 700 | 60 |

Floor plan about 855 x 1310 mm, highest stack 451 mm.
