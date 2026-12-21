# Carry and address-path structure for the native CPU

Follows NATIVE_MAP.md. Question: does writing the carries in parallel-prefix form, before the native
mapper sees them, shorten the critical path and cut the cores?

## Where the critical path was
NAND depth of each register's D input in the Hack-vN netlist (nl_hackvn.py):
- PC: 49 levels for all 13 bits. The path is D/A/M operand -> ALU (8-bit ripple adder) -> zero/negative
  flag -> jump decision -> PC mux.
- A register: 21 to 36, rising 2 per bit (the 13-bit address incrementer is a ripple chain).
- D register: 17 to 32 (ripple adder).
So the address incrementer was never critical (36 < 49); the ALU-to-jump path was.

## What was changed (isa/nl_hackvn_fast.py, kept next to nl_hackvn.py)
- `inc`: the 13-bit incrementer uses a Sklansky prefix AND for the carries, XOR for the sum.
- `alu`: the ALU's 8-bit adder is a Sklansky prefix adder (g = a and b, p = a xor b, (G,P) combined in 3 levels).
- `both`: both of the above.
- `zero`: `both` plus the zero flag taken in parallel with the final xor: zero(out) = no ? all-ones(f) : all-zeros(f).

Behaviour unchanged: every variant passes the K1 to K4 lockstep kernels and the 30-program fuzz
(22,915 instructions compared against isahack.py), same as the original.

## Result (native mapper, best of the k and w sweep; every mapping checked on 12,800 random vectors)

| variant | NAND | NAND depth to PC | native cores | T (phases) |
|---|---|---|---|---|
| ripple (original, NATIVE_MAP.md) | 705 | 49 | 4,555 | 38 |
| inc | 730 | n/a | 4,483 | 38 |
| alu | 723 | n/a | 3,979 | 32 |
| **both** | 748 | 43 | **3,932** | **32** |
| zero | 759 | n/a | 4,056 | 34 |

- The ALU adder is where the gain is: 6 fewer phases and 576 fewer cores. The incrementer alone gains
  72 cores and no phases, as expected (it was off the critical path); with the ALU fixed it adds a further 47.
- The parallel zero detect did not help: fewer NAND levels, but the mapper's result got worse (more cores
  and +2 phases). It does not fit inhibit/OR well because the "no ? all-ones : all-zeros" mux costs more
  than the xor it removes. Not used.
- Total effect so far against the NAND mapping of COUNT.md: 10,761 cores/T 84 -> 3,932 cores/T 32.
  A tick takes 32 x 28 us = 0.90 ms, about 1,100 ticks/s.

## What the remaining path is made of
At T = 32 the path is the operand muxes (zx, nx, zy, ny), the g/p stage, three prefix levels, the sum xor,
the function mux, the output xor, the 8-input zero tree, the jump decision and the PC mux. Each is
already about one to three phases; there is no more long chain to break up. Further gains need either
pipelining the jump (a branch delay slot, an ISA change) or moving the zero/negative test off the
critical path by registering the flags (one more state, one more tick on jumps).

## Not done
- ACC8 with the same change (its adder is also ripple).
- Address-path timing against the memory read (the RAM read time is outside the CPU count).
- Carry-select for the 13-bit address and for the 8-bit carry of a wider ALU (not needed at 8 bits).

## Files
`isa_additions/` here holds the new files for nand_ucc/isa/: `nl_hackvn_fast.py` (run
`PYTHONPATH=..:. python3 nl_hackvn_fast.py both out.netlist.txt`), `test_hackvn_fast.py <mode>`,
`fuzz_hack_fast.py <mode>`, and the exported netlists `hackvn_fast_{inc,alu,both,zero}.netlist.txt`.
Results: `sim/native_carry_results.txt`; run the mapper with `sdloop chain native <netlist> 12`.
