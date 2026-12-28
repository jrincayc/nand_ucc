# Small demonstrations (rungs 0-4)

Netlists: `demo/gen_demo.py` (run from `isa/`: `PYTHONPATH=..:. python3 ../world_1890_computer/demo/gen_demo.py ../world_1890_computer/demo/netlists`).
Counts: `NATIVE_WIND=1 sdloop chain native demo/netlists/rungN.netlist.txt 12` (native inhibit/OR mapper of NATIVE_MAP.md, checked on 12,800 random vectors; turns N0=29, N1=31, N2=6, Ni=8 as in WINDING.md).
Registers here are the CPU's kind: a loop of cores that circulates the bit every T phases (not the REGISTER.md ring-and-reader cell), so they need the clock running all the time.

| Rung | What | Cores | Windings | Turns | Wire (8 mm/turn) | T (phases) | Diodes (upper bound) |
|---|---|---|---|---|---|---|---|
| 0 | inhibit, OR, 2 delay cores (by hand, not mapped) | 4 | 14 | 278 | 2.2 m | - | 2 (inputs from switches need none) |
| 1 | one register bit with load | 3 | 12 | 220 | 1.8 m | 2 | 6 |
| 2 | half adder (sum, carry) | 9 | 31 | 626 | 5.0 m | 2 | 13 |
| 3 | half adder + full adder (2-bit add, switch inputs) | 29 | 102 | 2,028 | 16 m | 4 | 44 |
| 4 | A, B, S (2 bits each), carry flag, 3-state sequencer, 2-word diode ROM (1+1, 1+2) | 103 | 345 | 7,068 | 57 m | 6 | 139 + 4 ROM |

Diodes: one rectifier per input winding that is fed by another core (2 per inhibit or OR core, 1 per delay core); inputs fed from a switch or a bench driver may not need one, so these are upper bounds. ROM: 2 word-line cores (ld AND sel, ld AND NOT sel), 4 diodes (a0 has 2, b0 1, b1 1), no sense cores because the bit lines feed the register input windings.
Rung 4 composition: 27 inhibit/NOT, 13 OR, 59 delay/buffer (padding for equal depth and the T = 6 loops), 4 ONE cores.
