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
