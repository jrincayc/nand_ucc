# Information count for the computer (2026-12-28)

Question: how many bits does it take to specify the world_1890_computer, so that it
can be added to `claude/ESTIMATE.md` (the heritable-information count of the arm and
lathe cell)? **Figures marked (est.) are estimates, not measurements.**

## Method

Two coders from `world_1890_a/tools/` (in `origin/master`; my checkout was behind):

* **LZMA2** raw, preset 9 extreme, files as they are (`corpus_bits.py`, the convention of
  `ESTIMATE.md`). This is a lower bound: LZMA needs a dictionary of kilobytes to decode
  and the shop computers have 128 to 256 B of RAM.
* **Huffman** (`corpus_huffman.py`, added 2026-12-24 because of that RAM limit): one
  canonical Huffman table per kind of file, table cost counted, code lengths up to 15 as in
  R6's `huff.asm`. Byte and token codings are both computed; the lower is used. This is
  the figure a shop computer could actually decode, so it is the one to carry forward.

An earlier version of this file used `measure.py`'s comment stripping, which is not the
convention of `ESTIMATE.md`; that is dropped. Files are concatenated per kind, as the tools do.

## 1. Measured

| item | files | raw bits | LZMA2 | byte Huffman | token Huffman |
|---|---|---|---|---|---|
| CPU netlist and interface (Hack-vN with flags, 792 definitions) | `netlist_sim/data/hackvn_flags.{netlist,iface}.txt` | 143,920 | 23,216 | 71,423 | **64,429** |
| RAM select and read-out generator | `isa_additions/gen_memsel.py` | 20,920 | 10,544 | 13,713 | **13,569** |
| native mapper and winding rules (netlist to cores, phases, turns) | `sim/src/nativemap.rs`, `netcount.rs` | 199,976 | 55,856 | 115,867 | **88,012** |
| physical mapper (placement, wiring) | `netlist_sim/src/mapper.rs`, `phys.rs` | 214,400 | 58,688 | 120,772 | **92,034** |
| core and plate CAD, RAM and ROM stacks | `cad/*.py`, `cad/parts/*.py` | 43,280 | 16,688 | 29,059 | **23,033** |
| Huffman workload, assembly and macros (test program, not ROM) | `workloads/huff/` | 66,864 | 14,144 | 31,661 | 24,437 |

(The LZMA2 netlist figure here includes the interface file; it was 22,096 for the netlist alone.)
The netlist is very regular, so LZMA does 2.8 times better than token Huffman on it,
the largest gap of any item. A structured coding like the plan tape in `TAPE_CODING.md`
(op, relative operand references of about 10 bits each) would put the 792 definitions
near 20,000 to 25,000 bits (est., not built).

## 2. Not measured: no file exists yet

* **ROM image.** No 8 KiB image has been written. SYSTEM_SIZE.md and the shop-computer
  notes say the common core is about 1,900 words and one machine's code 800 to 900
  words: about 5.4 KB, 43,000 bits raw. Machine code does not compress under order-0
  Huffman; at 0.85 to 1.0 of raw that is **37,000 to 43,000 bits (est.)** (LZMA ratio 0.5
  to 1.0: 22,000 to 43,000). The physical rope holds all 65,536 bits of an 8 KiB ROM
  whatever the content.
* **Process plans for the computer's own parts.** `MATERIALS_1890.md` lists 11
  processes. At the fable's price of about 1,170 bits per process plan that is about
  12,900 bits (LZMA scale, est.). Scaled by the Huffman-to-LZMA ratio of the plan tape
  (1.7 to 1.9, `TAPE_CODING.md`): **about 22,000 to 25,000 bits (est.)**. No plans have
  been written in the checkable form of `plans_x`.
* **Numeric parameters.** Turns 10, 12, 2, 3, 10; L 70 uH; Rt 2.7; Rw 22; Rp 47; 5 diodes
  per loop; clock 3.8 At; driver 100 V, 150 ohm, 9 us, 10 uH; rails 9 V and 5 V: about 20
  numbers, **about 300 bits (est.)**. This week's tuning changed the design by well under
  1 kbit.
* **The mapper in the shop's language.** The mapper is Rust here. The shop computer
  cannot run Rust; a mapper it could execute would be a tape program, unwritten. The Rust
  source is a proxy for its size and includes simulation and test code, so it is an
  upper bound on what must be carried (and nobody has to carry it if a person maps by hand).

## 3. Totals, bits

| what a child must carry | LZMA2 (ESTIMATE.md convention) | Huffman (decodable by the shop computer) |
|---|---|---|
| CPU netlist and interface | 23,352 | 64,429 |
| RAM select and read-out generator | 10,544 | 13,569 |
| native mapper and winding rules | 55,856 | 88,012 |
| core and plate CAD | 16,688 | 23,033 |
| ROM image (est.) | 22,000 to 43,000 | 37,000 to 43,000 |
| process plans for 11 processes (est.) | 12,900 | 22,000 to 25,000 |
| parameters (est.) | 250 | 300 |
| **One computer** | **141,600 to 162,600: 0.14 to 0.16 Mbit** | **248,300 to 259,300: 0.25 to 0.26 Mbit** |
| plus the physical mapper | +58,688: 0.20 to 0.22 Mbit | +92,034: 0.34 to 0.35 Mbit |
| **Nine computers** (SHOP option B: common ROM core once, nine unit codes; ROM 76,000 to 153,000 LZMA, 130,000 to 153,000 Huffman, est.) | 0.19 to 0.27 Mbit | **0.34 to 0.37 Mbit** |
| one computer, mapping done by a person (no mapper) | 0.09 to 0.11 Mbit | 0.16 to 0.17 Mbit |

(LZMA2 netlist in this table is 23,352 with the interface and a few bytes of rounding; sums are rounded to 100 bits.)

## 4. What this says

1. `ESTIMATE.md` guessed 0.1 to 0.2 Mbit for the computer (interpreter ROM about 100
   kbit raw, netlist about 10 kbit). In the LZMA convention one computer is 0.14 to
   0.16 Mbit, inside that range. With Huffman, which the shop computers can decode, it is
   0.25 to 0.26 Mbit, about 1.3 to 2.6 times the guess; nine computers 0.34 to 0.37 Mbit.
2. Against the whole replicator the computer is still small. `TAPE_CODING.md` puts the
   lathe design at 6,092 Huffman bits per part type with checkable plans, 3.7 Mbit at
   600 types. One computer is about 7 percent of that and nine about 9 to 10 percent, so the
   central value moves by under 10 percent.
3. **Part count is not information.** One computer is 12,000 to 14,000 cores, about
   1 to 2 million winding turns; its description is about 20 bits per core under Huffman.
   The cost of the computer is labour and materials (winding, testing, replacing
   cores), not heritable bits.
4. The two largest items are the mapper (88 kbit) and the netlist (64 kbit under Huffman,
   a weak spot of the coder: the tape-style structured coding should cut it by half or
   more). A person mapping by hand removes the mapper; the ROM then stops being small
   (37 to 43 kbit) and is the third item.

## 5. Reproducing

Run from the repository root with `world_1890_a/tools/corpus_huffman.py` (functions
`read`, `byte_cost`, `token_cost`) imported, and the file lists of section 1;
LZMA2 as in `corpus_bits.py` (`lzma.compress(b, format=lzma.FORMAT_RAW,
filters=[{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME}])`, bits = 8 x bytes).
