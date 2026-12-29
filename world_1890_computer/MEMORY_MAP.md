# Address map for the 256 B RAM / 8 KiB rope ROM computer (proposal)

Constraints: the existing kernels (K1-K4 in netlist_sim/data) assume RAM from 0x0000, the arm log window at 0x0FF0-0x0FFF
and program ROM from 0x1000, with a 13-bit address. The new ROM is 8 KiB, so the address grows to 14 bits (the Hack-vN
variants with 14 and 15 bit addresses exist, per the project owner). I kept the old addresses so kernels do not need
relinking.

| range | contents | size | notes |
|---|---|---|---|
| 0x0000-0x00FF | RAM | 256 B | metal-core word-organised RAM (RAM_LSM.md) |
| 0x0100-0x0FEF | unmapped | | reads 0, writes ignored |
| 0x0FF0-0x0FFF | arm and I/O registers | 16 B | ring registers (REGISTER.md), write strobe only; reads give 0 |
| 0x1000-0x1FFF | ROM bank 0 | 4 KiB | rope groups 0-7 |
| 0x2000-0x2FFF | ROM bank 1 | 4 KiB | rope groups 8-15 |
| 0x3000-0x3FFF | unmapped | | reads 0 |

Why two banks instead of one 8 KiB block: the ROM sits at 0x1000, so offset = address - 0x1000 would need a subtractor. With bank
bits a13, a12 = 01 and 10, each 4 KiB bank is addressed by a11..a0 directly and the 2-bit bank code just selects which half of the
rope groups is read.

## Decode (estimate; not built in a netlist)
- RAM select = NOR(a13..a8): 6 inputs, about 3 OR cores plus one inhibit.
- Arm select = a13..a4 equal 0x0FF: 10 inputs, about 5 cores.
- ROM bank 0 = a12 and not a13; bank 1 = a13 and not a12: 2 inhibit cores.
- Read-data gating (unmapped reads give 0) is already free in the memory model: the memory OR collects the selected block only.
- Total about 12-15 cores; it sits inside the address-ready budget of 4 levels in MEMORY_LATENCY.md, but the RAM and ROM
  predecode consume the same address bits, so the 14-level ROM path of MEMORY_LATENCY.md applies (rope-select replaces the 64-word-core fan-out).

## Changes needed in netlist_sim
`Machine` uses a 0x1FFF mask and `rom[a - 0x1000]`: change to a 14-bit mask, ROM visible at 0x1000-0x2FFF, unmapped above.
The Hack-vN netlist needs a 14-bit address output (the iface lists `addr` wires; check `isa/nl_hackvn_flags.py` for the width).

## Result: 14-bit Hack-vN in netlist_sim
The registered-flags Hack-vN was rebuilt with 14-bit PC and A (`NL_AW=14`, isa/nl_hackvn_flags.py). Kernels K1-K4 give the same tick
counts and final RAM and arm log as before (26,475 / 29,730 / 7,979 / 90,286). Cost: 3,610 cores at T=38 instead of 3,414 at
T=36 (k=4, w=8, 6-level memory placeholder), about 6 percent more cores; with the 14-level ROM path 4,489 cores.
RAM limited to 256 B (`NS_RAM=256`): **K1 and K4 pass, K2 and K3 fail.** RAM bytes touched: K1 19, K4 50, K2 590, K3 835.
The 256 B figure therefore holds for two of the four kernels; K2 and K3 either need 1 KiB of RAM (about 9,000 cores with metal-core RAM,
SYSTEM_SIZE.md) or must be restructured to stream their buffers from tape (a 4x smaller footprint is needed for K3).
This needs a decision: is a 256 B RAM the right target for the shop computer, or do the plan operations need more? SHOP_COMPUTER_NEEDS.md
puts one CNC machine at about 64 bytes of state, which fits; K2 and K3 are test workloads, not shop code, so they may simply be wrong yardsticks.

## Result: K5 (Huffman decoder) fits the 256 B RAM
The tape decoder workload (workloads/huff) uses 33 bytes of RAM and 891 bytes of ROM and passes on the 14-bit netlist with `NS_RAM=256`.
The two kernels that do not fit (K2, K3) are test workloads rather than shop code; K1, K4 and K5 are the yardsticks that fit.

![computer overview](figures/computer_overview.svg)

## Layer 3: memory select and read-out as mapped cores (added)

`isa_additions/gen_memsel.py` builds two combinational NAND blocks, `netlist_sim comb` maps them to inhibit/OR cores
with the same fan-out legaliser as the CPU (data in `netlist_sim/data/mem/`). `memsel` was checked against the
address map for every address 0x0000-0x33FF and 2,000 random 14-bit addresses, with we=0/1 (0 mismatches); the 4,096 ROM
words get 4,096 distinct (row, column) pairs.

| block | cores | depth |
|---|---|---|
| memsel, first version (16 groups x 16 rows + 16 columns) | 4,091 | 4-9 levels |
| memsel, coincident 64 rows x 64 columns (Cu2O disc is the second AND) | 2,779 | rows 6-7, columns 3-5, RAM words 5-8, arm strobes 8-9 |
| memout (OR 16 group sense lines, byte pick by a0, OR RAM data) | 335 | 7 levels |

- Cost is dominated by fan-out copies (1,279 of 2,779): each predecode line feeds 8 products, and each product
  line needs a ONE-gated driver. The 256 RAM word-line ANDs are the largest part; making the RAM coincident-select too
  (X-Y planes) would remove most of it but changes the RAM plane and is not done.
- This replaces the 12-15 core decode estimate above, which covered only the RAM-limit compare. The full decode
  and read-out is about 3,100 cores, comparable to the 3,600-4,500 core CPU.
- Memory latency from the mapped parts: row select 7 + select/read about 2 + memout 7 = about 16 levels (was set by hand at
  14). At mem=16: CPU 4,637 cores, T=48; K5fast passes (220,127 ticks, 3.4 s run time). Time per instruction rises
  with T (measured 2.7 ticks per instruction: 3.7 ms at T=48 vs 3.5 ms at T=46; the earlier "6 ticks" figure was wrong).
- Whole computer now: CPU 4,637 + memsel/memout 3,114 + ROM 4,500 + RAM 256 B + tape = about 15,000-16,000 cores.
- Not yet modelled: wire R/L and sneak paths in the 64x64 matrix, the select/read time of a rope core in levels
  (taken as 2), the line drivers' current limit, faults in the select logic (they are now ordinary cores, so
  `NS_X` fault injection applies to them once they are wired into the machine run).

### Layer 3 run with the memory built from cores (`NS_MEMCORES=1`)

`netlist_sim run ... mem=16` with `NS_MEMCORES=1 NS_RAM=256` now takes every memory access through the mapped `memsel` and
`memout` core networks (data in `data/mem/`, `NS_MEMDIR` to change). The ROM is a rope: word core (row, column) is selected by
the decode lines, sense group = column/4 (256 word cores per sense wire), each stored 1 is a wire through the word core. RAM
is a word plane selected by one of 256 word lines. The arm window is written through the 16 `armstrobe` lines.
The word cores themselves are behavioural (they do not yet have faults).

- Read test: every RAM address below 0x100 and every ROM byte, 0 bad reads (`NS_MEMTEST=1`).
- K1, K4, K5fast and K5 all PASS (26,475 / 90,286 / 220,127 / 671,636 ticks; ram and arm logs equal).
- **Core counts corrected.** `stats.total` counts one delay chain per source and over-counts what is actually built when
  chains are shared. The physical list (checked for fan-out and levels) holds, excluding source inputs: CPU 4,523 (stats 4,637),
  `memsel` 2,234 (stats 2,779), `memout` 335. So the decode and read-out are about 2,570 cores, not 3,100, and the
  whole machine is about 15,000 cores. `report` now prints the list size.
- Faults: `NS_X` is applied to the CPU, `memsel` and `memout` with separate seeds. K1 over 30 seeds: x0.5 29/30, x0.75 26/30,
  x1.0 14/30 passes, matching the no-fault chance from the summed expected faults (99 %, 95 %, 44 % at x1.0 when both
  are added).
- Found while testing: first version of the ROM word index forgot that bank 1 (0x2000) has a12 = 0; the read test caught it.

### RAM select redesigned: 16 x 16 coincident diode matrix

RAM_LSM.md already feeds each select core's drive winding through a diode in a row/column matrix, so the 256 decoded
word lines in the first `memsel` were redundant. Now `memsel` outputs 16 row lines (gated by the RAM region, a13..a8 = 0)
and 16 column lines (a3..a0), and the Cu2O disc in series with each select core is the AND, exactly as for the ROM.
RAM_LSM.md itself is unchanged (read, write, bias, information current).

| | before | after |
|---|---|---|
| `memsel` physical cores (list, without inputs) | 2,234 | 1,092 |
| RAM line drivers | 256 | 32 |
| select discs | 0 for RAM | 256 (Cu2O, same as ROM) |
| decode + read-out cores | about 2,570 | about 1,430 |

- Verified: all 14-bit addresses 0x0000-0x33FF plus 2,000 random, we 0/1 (0 mismatches); read test 0 bad reads;
  K1, K4, K5fast pass (same tick counts). Critical path is still the ROM row select (7 levels), so memory latency stays 16.
- K1 with `NS_X=1.0`: 17/30 pass (expected 47 %; was 14/30), faults now fewer because fewer cores.
- Whole machine about 14,000 cores (CPU 4,523 + select/read-out 1,430 + ROM 4,500 + RAM about 2,400 + tape interface).
- Cost: 256 more discs, each 4.8 cm2 (1,230 cm2 of oxidised copper): the select drive is 0.73 A in a 10-turn winding (the 0.58 A
  I quoted earlier is the word-loop current). Sneak paths: see MATRIX.md; both matrices need push-pull drivers on every line.

Detail figures: `figures/computer_overview.svg` (blocks), `figures/ram_word_detail.svg` (one RAM word at winding level),
`figures/rom_rope_detail.svg` (ROM select matrix and rope sense wires).

CPU figure: `figures/cpu_datapath.svg` (registers, muxes, ALU, control as named nets; instruction timing). Cell level: `ADDER_LOGIC.svg`, `REGISTER_BIT.svg`.

Select matrices (sneak paths, disc area, driver current, RAM select transient): `MATRIX.md`.

### RAM select transient (summary; details and table in MATRIX.md)

Run with the disc capacitance (`sdloop chain seltrans`): each unselected crossing's disc capacitance sends a displacement current through its
10-turn winding on every select edge, 6.4 At with stiff drivers and 1 us edges against a set threshold of 2.7 At (0.21 At plus the 2.5 At bias). The 32 RAM
line drivers therefore have to be slow, resistive push-pull stages: about 5 ohm, rails 12.3 V (selected row) and 8.5 V (columns), edges set by the line RC
(1.5 uF), about 10 us rise to the read mmf. Spurious peak then 51 % of the threshold at book spreads, 91 % at x1.5: thin, and it scales with the disc capacitance,
which is still a fitted number.
**Update: RAM_LSM rerun with this waveform fails (0/12 builds), so the disc matrix is out for the RAM; the anticoincidence drive (RAM_LSM.md, no discs, 32 current drivers) works in the model.** The memory-latency figure (16 levels) is unchanged. My earlier "25 uF per RAM line, 175 us to charge" was wrong: a line has 16 discs, 1.5 uF.

## Anticoincidence RAM select and ROM restore in the netlist (2026-12-27)

`gen_memsel.py` now builds the RAM column line as `ramcol[y] = (RAM region) AND NOT (column y selected)` (one inhibit core each), so every column except the selected one is driven in the read (RAM_LSM.md, anticoincidence select). The old column line was the predecoded address itself. `memsel` mapped: 1,352 cores (was 1,321 in the same mapper, +31), ramcol at levels 4-6 (was 2-3), ramrow 4-5; the rows of the ROM and the arm strobes (levels 6-8) still set the memory latency, so mem=16 is unchanged. Checked: 0 mismatches over addresses 0x0000-0x33FF and 0x3FFF with we=0/1 (RAM row = a7..a4, selected column = a3..a0 is the one idle line). `netlist_sim` now takes the selected RAM word as row active and column idle (`src/main.rs`): K1 (26,475 ticks) and K5fast (220,127 ticks) PASS at mem=16 with `NS_MEMCORES=1 NS_MEMTEST=1 NS_RAM=256`, 0 bad reads.

Not in `memsel`, counted by hand (estimates): the 32 RAM line drivers (a control core and a switch core each, about 64 cores plus 32 batteries and series resistors), the 64 ROM set drivers and about 130 delay cores for the ROM restore (ROM.md). That is about 350 cores, under 3 % of the machine, so the whole computer stays about 14,000 to 15,000 cores. The RAM no longer needs its 256 Cu2O discs (1,230 cm2); the ROM still needs its 4,096 reset discs.

## Line drivers in the totals (2026-12-27)

A mapped netlist cannot hold the driver stages: the mapper folds a buffer (two NANDs in series) away, so putting them into `gen_memsel.py` only added fan-out copies (checked: 1,667 cores with no extra level). They are counted by hand and enter the timing as two more memory levels (a control core and a switch core per line):

| Item | Lines | Cores each | Cores |
|---|---|---|---|
| RAM row and column drivers | 32 | 2 | 64 |
| ROM select drivers (64 rows, 64 columns) | 128 | 2 | 256 |
| ROM set rows (restore), two-core delay, then control and switch | 64 | 4 | 256 |
| Total | | | 576 |

`netlist_sim ... mem=18` (memory 16 + 2 levels): CPU 4,739 cores (was 4,637 at mem=16), T = 50 levels (was 48), read data at level 23; K1 and K5fast PASS with the mapped `memsel`/`memout`. Time per instruction about 3.8 ms (2.7 ticks of 1.4 ms).

Whole computer: CPU 4,739 + memsel 1,352 + memout 335 + drivers 576 + ROM 4,352 (4,096 word and 256 sense cores) + RAM 2,304 (256 select and 2,048 memory cores) = **13,658, about 13,700 cores**, plus the tape interface. The earlier figure of 15,000 to 16,000 used the first, much larger `memsel`. The switch cores are power cores (larger flux, a few turns on a heavier wire), not logic cores, so 576 understates the winding cost of the drivers; the 40 V batteries and series resistors are not counted.

## Tape port window (2026-12-29, TAPE_MACHINE.md)
Reads of 0x0FE0 to 0x0FEF are no longer unmapped: 0x0FE0 reads the tape reader row and writes the punch data latch; 0x0FE1 reads status (reader ready, punch ready, tape out) and writes control (strike, punch feed, reader feed). Decode a13..a4 = 0x0FE. The arm window 0x0FF0 to 0x0FFF is unchanged. In the Python model (`isa_additions/tape_device.py`) the window overrides RAM bytes 0x0FE0 to 0x0FEF.
