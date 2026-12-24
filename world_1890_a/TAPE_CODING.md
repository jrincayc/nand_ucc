# Coding the plan tape for a small computer (2026-12-24, README step 125)

Question: could the shop computer (8 KiB ROM, 128 to 256 B RAM) read a compressed tape? Measured on the 293 checkable plans (`plans_x/`, 5,727 lines, 20,149 numbers, 9,821 word arguments, 794 distinct words). Run from `world_1890_a/`: `python3 tools/tape_study/tape.py; python3 tools/tape_study/measure.py; python3 tools/tape_study/delta.py`.

Representation (my choice, not a design): one op per line, numbers as 0.01 mm integers, word arguments as indices into a 794-entry dictionary (the dictionary's own text is not counted). The earlier 266 kbit tape estimate (5 bits per op + 12 per number) left out the word arguments.

| Coding | Bits | RAM to decode |
|---|---|---|
| Plain bytes (3 per number, 2 per word) | 972,000 | none |
| Huffman per field, no modelling | 426,000 | about 8 B plus tables in ROM |
| Huffman, numbers as deltas, op implies count and types | about 300,000 (ops 20k, words 73k, numbers 201k, tables about 5k) | about 8 B |
| LZSS window 64 / 128 / 256 / 1024 / 4096 | 622k / 563k / 518k / 433k / 387k | the window |
| LZMA2 (4 KiB dict, lc 0 pb 0) / default | 238k / 208k | about 8 KiB |

Reading: delta plus Huffman gets within about 30 to 40 % of LZMA2 with no window. LZSS needs a window the RAM does not have and loses to modelled Huffman even at 4 KiB. R6's canonical Huffman routine (`rndp_r6/hack/huff.asm`, 59 lines, about 6 working bytes) is the right size. Instruction counts are estimates, not run.

## Whole-design cost with Huffman only (2026-12-24, README step 126)

`python3 tools/corpus_huffman.py --lzma` (adds `--json FILE` to save). One Huffman table per kind of file, table cost counted, code lengths limited to 15 as in R6's `hcnt`. Three codings: byte (order 0), token (identifiers, white-space runs and single characters, with the dictionary spelling counted), and for the checkable plans a structured tape (op, word and delta-number fields). Bits, today's files:

| Kind | raw | byte Huffman | token Huffman | structured tape | LZMA2 |
|---|---|---|---|---|---|
| part geometry (242) | 1,118,488 | 688,422 | 507,839 | | 301,120 |
| specifications (256) | 321,648 | 203,178 | 141,717 | | 97,056 |
| plans, terse (259) | 352,032 | 230,331 | 150,644 | | 98,928 |
| plans, checkable (293) | 1,432,328 | 906,531 | 602,729 | 331,897 | 254,176 |
| assembly scripts (27) | 1,227,040 | 776,496 | 599,499 | | 336,672 |
| checking tools (6) | 203,720 | 129,313 | 106,363 | | 69,544 |
| libraries (3) | 34,760 | 21,707 | 19,749 | | 15,200 |
| wires (1) | 32,488 | 20,015 | 15,164 | | 6,744 |

The three summary rows of ESTIMATE.md, recomputed on today's files (the files have grown since ESTIMATE.md, so the LZMA2 column is higher than its 0.68, 0.83 and 0.93 Mbit):

| Tier | byte | token | best per kind | LZMA2 |
|---|---|---|---|---|
| minimal (geometry, terse plans, assembly, libraries, wires) | 1.74 Mbit (7,178/type) | 1.29 Mbit (5,343) | 1.29 Mbit (5,343) | 0.76 Mbit (3,135) |
| with checkable plans | 2.41 Mbit (9,972) | 1.74 Mbit (7,211) | 1.47 Mbit (6,092) | 0.91 Mbit (3,776) |
| with specifications | 2.62 Mbit (10,811) | 1.89 Mbit (7,796) | 1.62 Mbit (6,677) | 1.01 Mbit (4,178) |

Ratios to LZMA2: byte Huffman about 2.3 to 2.6 times, token Huffman about 1.7 to 1.9 times, structured tape for the plans 1.3 times. Scaling the best-per-kind figure by part type count (6,092 bits per type with checkable plans): 600 types 3.7 Mbit, 2,400 types 14.6 Mbit.

The structured plan tape is 331,897 bits: ops 20,711, counts for variable-arity ops 10,408, argument-type flags 4,542, word arguments with their dictionary spelling 98,940, numbers 197,296. This replaces the 266 kbit estimate, which had left out the words, counts and flags.
