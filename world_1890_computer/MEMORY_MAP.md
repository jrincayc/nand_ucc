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
