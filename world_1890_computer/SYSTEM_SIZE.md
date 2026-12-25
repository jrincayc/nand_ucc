# One computer: CPU + 256 B RAM + 8 KiB ROM + tape (2026-12-21)

Sizing guidance from Joshua: about 256 bytes of RAM (one CNC machine needs about 64 bytes of state), about 8 KiB of ROM
(SHOP_COMPUTER_NEEDS.md), everything else from paper tape. Wire and insulation are stock items.
Parts are from NATIVE_CARRY.md (CPU), RAM_LSM.md (RAM), ROM.md scaled up (ROM, **not simulated**).

## Totals for one computer
| part | cores | diodes | turns (approx.) |
|---|---|---|---|
| CPU, Hack-vN, prefix carries and registered flags (T = 26, NATIVE_CARRY.md) | 2,950 | none counted | 200,000 |
| RAM 256 x 8, word-organised metal cores (RAM_LSM.md) | about 2,400 | 256 to 512 selection | 17,000 |
| ROM 8 KiB, ROM.md design scaled up (option R1 below) | **about 25,500** | **about 29,000 data** | **about 1.7 million** |
| tape reader interface (8 contact input cores, strobe, counter) | about 100 | | |
| **Total** | **about 31,000** | about 29,500 | **about 1.9 million turns, about 15 km of wire** |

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
