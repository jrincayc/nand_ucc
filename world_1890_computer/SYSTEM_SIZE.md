# One computer: CPU + 256 B RAM + 8 KiB ROM + tape (2026-12-21)

Sizing guidance from Joshua: about 256 bytes of RAM (one CNC machine needs about 64 bytes of state), about 8 KiB of ROM
(SHOP_COMPUTER_NEEDS.md), everything else from paper tape. Wire and insulation are stock items.
Parts are from NATIVE_CARRY.md (CPU), RAM_LSM.md (RAM), ROM.md scaled up (ROM, **not simulated**).

## Totals for one computer
| part | cores | diodes | turns (approx.) |
|---|---|---|---|
| CPU, Hack-vN, prefix carries and registered flags (T = 26, NATIVE_CARRY.md; the netlist_sim CPU is 3,610 cores at T = 38) | 2,950 | **about 19,000** (3,787 loops x 5 diodes, ANALOG.md; was none counted) | 200,000 (+2,760 for the split loops) |
| RAM 256 x 8, word-organised metal cores (RAM_LSM.md) | about 2,400 | 256 to 512 selection | 17,000 |
| ROM 8 KiB, ROM.md design scaled up (option R1 below) | **about 25,500** | **about 29,000 data** | **about 1.7 million** |
| tape reader interface (8 contact input cores, strobe, counter) | about 100 | | |
| **Total** | **about 31,000** | about 29,500 | **about 1.9 million turns, about 15 km of wire** |

**Diode count (added 2026-12-29):** the closed-loop fix needs 5 diodes per loop and one loop per inhibit winding: 3,787 loops, about 19,000 loop diodes for the CPU alone (1N4148 in the demo; Cu2O discs in the 1890 version, which the material matrix says run above their assumed rating). The RAM adds its selection discs, the ROM its own.

**The ROM is about 80 percent of the cores and of the winding.** The CPU is about 10 percent.

## Why the ROM is so large
ROM.md's diode ROM is 3 cores per word: one word core plus two fan-out-2 buffer trees (the predecode lines
each reach 64 to 128 word cores through binary trees, n-1 buffers for n leaves). 8,192 words x 3 = about 25,500.
The data diodes are one per 1-bit: 65,536 bits, about 45 percent ones, about 29,000 diodes (hand placed;
a polarity bit per word could cut that a little).

## Options for the ROM (all scaled from ROM.md, none simulated)
| option | cores | data diodes | big diodes | note |
|---|---|---|---|---|
| R1: 8,192 words x 8 bits, as ROM.md | about 25,500 | about 29,000 | | baseline |
| R2: 4,096 words x 16 bits, byte select after the read | about 13,000 | about 29,000 | | each word core drives 16 parallel branches (2x the load of ROM.md's 8; the ROM.md "needs simulating" item gets worse) |
| R3: a select core per word, driven through a row/column diode matrix as in the RAM | about 9,400 + 192 power drivers | about 29,000 | **about 16,400 selection diodes at 0.3 to 0.7 A** | Cu2O discs of 2 to 5 cm2 for each: not credible by hand; germanium is later than 1890 |
| R4: 2 KiB ROM (bootstrap and a thin interpreter), the rest streamed from tape | about 6,650 | about 7,400 | | the code that cannot be tape-streamed stays in ROM |

## Address space (a consequence for the CPU)
Hack-vN has a 13-bit address, 8 KiB in all, with the ROM at 0x1000 and the arm registers at 0x0FF0 to 0x0FFF
(HACK_VN.md). 8 KiB of ROM plus 256 bytes of RAM does not fit. Either ROM at 0x0100 to 0x1FFF (7.75 KiB, the reset value
PC_RESET changes and the arm registers move) or a 14-bit address (3 more register bits and a longer incrementer;
about 1 percent more cores). Not yet changed in the netlist.

## What this says
1. A computer of this design is mostly a ROM. Winding 15 km of wire onto about 31,000 cores (WINDING.md) is
   months of work, so the ROM must be shrunk before the machine design is final.
2. The paper tape, by contrast, is cheap: 8 KiB is 65,536 bits, about 8,200 rows, about 21 m at 10 rows per inch.
   A tape-resident interpreter would cost only a bootstrap in ROM if the CPU could execute from tape. Hack-vN fetches
   instructions from addresses; a tape stream is not addressable. Options: load blocks from tape into RAM (needs
   a bigger RAM: 1 KiB of RAM is about 9,000 cores, about the cost of R3) or interpret tape ops with a small
   resident interpreter (R4), which is how SHOP_COMPUTER_NEEDS.md already frames the plan ops.
3. Of the 8 KiB, the common core (1,900 words) and one unit's code (800 to 900 words) are about 5.4 KB, so 8 KiB is
   a sound size for a computer that serves one machine. Nine such computers would need nine ROMs: the SHOP doc's
   option B at 8 KiB each is 9 x 31,000 = 280,000 cores.
4. The counters from SHOP_COMPUTER_NEEDS.md (43 counters at 300 to 400 cores each, about 13,000 to 17,000 cores)
   were costed with ripple logic and need to be recounted with the native mapper; that is likely a large fraction
   smaller (a 19-bit counter is mostly register bits plus an increment).

## Open
- Decide the ROM organisation and size (R1 to R4) before more CPU work; simulate one ROM word core driving 8 or 16
  diode branches (ROM.md item 1, still open).
- Address map for 256 B RAM + ROM + arm registers.
- Recount counters and output latches natively (SHOP_COMPUTER_NEEDS.md section 2).
- A tape reader and writer design (mechanical: contact fingers through the holes, a feed motor module; the writer
  is an 8-punch solenoid head): counted here only as 100 cores, not as machines.

## R2 simulation result
See ROM.md. R2 output works with germanium only. The select side needs power drivers, so R2's real cost lies between R2 (about 13,000 cores) and R3 (about 9,400 cores plus 192 drivers). Cu2O diodes fail both.

## Update: with R5 (core-rope ROM)
ROM.md now recommends R5 (8 KiB, about 4,500 cores, Cu2O select discs, no data diodes). One computer is then roughly
CPU 3,100-4,300 + RAM 256 B + ROM 4,500 + tape interface = about 12,000-14,000 cores, ROM no longer the 80 % item. Nine computers
(SHOP option B): about 110,000-130,000 cores, of which the ROM is a third.
Reliability: netlist_sim fault injection (README) shows nearly every stuck core is fatal; at 12,000+ cores a per-core defect
rate of 1e-5 gives about 11 percent chance that a machine is fully good, so a core tester and plug-in replacement are required.

## Update 2026-12-29: with the memory data register (MEMORY_LATENCY.md, last sections)
CPU 2,947 (netlist_sim, T = 26) + MDR and wait logic about 90 (estimate) + memsel 1,352 + memout 335 + drivers 576 + ROM R5 4,352 + RAM 2,304 = **about 11,950 cores**, against 13,658 with the 4,739-core in-tick CPU (MEMORY_MAP.md). If the register hold in a wait tick is built as logic (about 165 cores) instead of gated strobes: about 12,100. K4 takes about 121 s instead of 116 s (R2) or 137 s (R3 style). Counts of diodes (CPU about 19,000 loop diodes) and turns above are for the in-tick CPU and shrink by about a third for the CPU part; they have not been recounted.

**Correction 2026-12-29 (MDR built into the netlist, MEMORY_LATENCY.md last section):** the CPU with MDR is 3,216 cores at T = 26 with gated register strobes (not 2,947 + 90), 4,032 at T = 28 with logic hold. Whole computer about 12,100 (gated) or 12,950 (logic hold), against 13,658 in-tick. The 11,950 above is superseded.

Strobe gate built as cores (STROBE_GATE.md): CPU with MDR 3,230 cores at T = 26; whole computer about 12,150.

With the 26-core tick one-shot ring (STROBE_GATE.md): CPU with MDR, strobe gate and one-shot 3,256 cores at T = 26; whole computer about 12,180, plus register cells and strobe trees (about 530) that no variant counts.

**All-in count 2026-12-29 (STROBE_GATE.md, last section): CPU with MDR, strobe gate, tick ring, register cells and strobe trees = 3,853 cores at T = 30; whole computer about 12,770 cores (in-tick CPU: 4,914 at T = 50, whole computer about 13,830). This supersedes the 12,150 above, which left out the cells and trees.**

**Baseline 2026-12-29: in-tick CPU (4,914 cores at T = 50, whole computer about 13,830) stays the reference; the MDR figures (3,853, about 12,770) are the optional saving (see STROBE_GATE.md, last section).**

**Tape reader and punch pair (TAPE_MACHINE.md, 2026-12-29): about 125 cores of ports (was 100), plus the mechanics (not counted as cores).**

**Tape ports corrected 2026-12-29 after the contact and relay simulations: about 80 cores per reader and punch pair (TAPE_MACHINE.md).**

**CPU count by explicit build 2026-12-29 (CPU_CAD.md): the in-tick CPU is 4,873 cores at T = 50 (was counted as 4,914): 5,114 loops, 25,570 diodes, 122,394 demo turns.**

**Whole machine by explicit build 2026-12-29 (CPU_CAD.md, MEMORY_CAD.md): about 13,380 cores (CPU 4,873, decode 1,130, read-out 600, ROM 4,352, RAM 2,344, tape ports about 80), 35,355 loop diodes and 4,096 Cu2O discs; floor plan about 855 x 1,310 mm.**
