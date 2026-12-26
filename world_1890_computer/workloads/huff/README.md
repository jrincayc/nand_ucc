# K5: canonical-Huffman decode workload (rndp_r6/hack/huff.asm)

Why: the tapes will hold compressed plans (TAPE_CODING.md), so the computer has to run a decoder. This workload is the R6 routine
`huff.asm` (copied unchanged: `rds` / `rdh`) with the macro library `macros.asm` and the `rdb` and `add16` subroutines taken from
`r2c/src/builder_c.asm`, plus a short driver that decodes a stream and writes each symbol to arm register 0.

Data: 600 symbols drawn from 40 candidates with a geometric skew (22 distinct appear, longest code 9 bits), canonical Huffman
packed by the same algorithm as `rndp_r6/huff_pack.py`: 256 stream bytes plus the 9-entry `hcnt` and 22-entry `hsym` tables.
This is a stand-in for the delta-coded plan tokens; real tape data would have a different mix and longer codes.

Build and check (HACK_AB=13 so ROM_BASE is 0x1000 like K1-K4):
    python3 make_huff.py WORKDIR                        # assembles, writes rom.bin and expected.txt
    cd ../../../isa && NL_AW=14 PYTHONPATH=..:. python3 ../world_1890_computer/isa_additions/export_k5.py WORKDIR OUTDIR
The export runs the reference CPU model and the gate netlist together, checks that the arm logs agree and that the 600 decoded
symbols equal the 600 encoded ones, and writes `K5.prog.txt` (now in netlist_sim/data/).

## Results
| | |
|---|---|
| RAM variables | 33 bytes (the whole workload fits the 256 B RAM; K2 and K3 do not) |
| ROM | 891 bytes (code about 640 bytes, data 256 + 31) |
| instructions | 252,130 for 600 symbols: **420 per symbol**, about 123 per code bit (3.4 bits per symbol here) |
| ticks | 671,636 (the 14-bit CPU, 2.66 ticks per instruction) |
| netlist_sim, 256 B RAM | PASS at 6-level memory (3,610 cores, T=38) and at 14-level ROM path (4,489 cores, T=46) |
| time at 28 us per level | 714 s (T=38) or 865 s (T=46): 1.2 to 1.4 s per symbol, about 0.35 to 0.42 s per compressed bit |

Consequence: a 300 kbit compressed plan tape (TAPE_CODING.md, delta plus Huffman) is about 88,000 symbols, so decoding it with this routine
takes about 29 to 35 hours of computer time. That is slower than the tape reader needs, but a plan is machining time anyway; still,
this routine is the generic R6 one (variables in RAM, every call goes through macros), and a hand-tuned decoder could probably be 3 to 4 times faster.
The decode loop also contains the 16-bit `add16` subroutine and two `rdb` calls per code bit; a flat table-driven decoder is the obvious next step.
Not covered: the loop counter in the driver (it counts 600 exact symbols), tape reader timing, errors on the tape.

## K5fast: tuned decoder (`DECODER=fast python3 make_huff.py WORKDIR`)
Same canonical code, same stream and tables, same 600 symbols, hand-written inline loop instead of the R6 subroutines:
no CALL/RET and no macro scaffolding in the hot path, 8-bit arithmetic only (the stream pointer carries only when its low byte wraps),
`hcnt` and `hsym` placed in one 256-byte ROM page so a table read is `AP; D=M` on a pointer whose high byte never changes, and the
bit buffer shifted by adding it to itself. Checked the same way (reference model equals the gate netlist, 600 symbols equal).

| | R6 `huff.asm` (K5) | tuned (K5fast) | ratio |
|---|---|---|---|
| instructions for 600 symbols | 252,130 | 80,712 | 3.1x |
| per symbol | 420 | 135 | |
| ticks | 671,636 | 220,127 | 3.05x |
| RAM variables | 33 B | 10 B | |
| ROM (code + tables + stream) | 891 B | 768 B | |
| time per symbol at T=38 / T=46 | 1.19 / 1.44 s | 0.39 / 0.47 s | |
| 88,000-symbol plan tape at T=38 / T=46 | 29 / 35 h | 9.6 / 11.6 h | |

Where the 135 instructions go: about 34 per code bit that does not end the symbol (bit-buffer check and shift 11, d update 5, count fetch and
compare 9, idx and d update 9) and about 28 for the last bit and the symbol lookup. Further gains are possible but unmeasured: a lookup table indexed by the next 6 to 8 bits needs variable shifts (no shift
instruction; each shift is an add to itself), which eats most of the gain, so I would expect another 1.5x to 2x at best from table methods, not another 3x.
The stream format (MSB-first canonical Huffman, tables in ROM) is unchanged, so the tape coding in TAPE_CODING.md does not need to change.
