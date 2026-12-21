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

## ACC8 with the same change
`isa/nl_acc8_fast.py` replaces ACC8's inline ripple adder (carry-in is a variable, so it enters the
prefix tree as an extra bit 0) with a Sklansky prefix adder. Passes K1 to K4 lockstep and 30 fuzz programs
(16,287 instructions). NAND 1,203 -> 1,240. Native mapping: **5,761 cores, T = 32** (was 6,701, T = 40;
NAND mapping 15,673, T = 88). Results: `sim/native_acc8_prefix_results.txt`.

## Not done
- Address-path timing against the memory read (the RAM read time is outside the CPU count).
- Carry-select for the 13-bit address and for the 8-bit carry of a wider ALU (not needed at 8 bits).

## Files
`isa_additions/` here (also `nl_acc8_fast.py`, `acc8_fast_run.py [write]`, `fuzz_acc8_fast.py`, `acc8_fast.netlist.txt`) holds the new files for nand_ucc/isa/: `nl_hackvn_fast.py` (run
`PYTHONPATH=..:. python3 nl_hackvn_fast.py both out.netlist.txt`), `test_hackvn_fast.py <mode>`,
`fuzz_hack_fast.py <mode>`, and the exported netlists `hackvn_fast_{inc,alu,both,zero}.netlist.txt`.
Results: `sim/native_carry_results.txt`; run the mapper with `sdloop chain native <netlist> 12`.

## Registered flags (ISA change, Hack-vN)
`isa/nl_hackvn_flags.py` (with the prefix adder and incrementer): the ALU's negative and zero flags are
registered at the end of the execute tick (2 DFF), and a jump is resolved in an extra tick J, entered only
when the instruction has jump bits (so non-jump C-instructions cost the same as before). The jump logic and the
PC mux leave the ALU path, which now ends at the flag flops and at A and D.

Semantic change: the jump target is **A after the instruction**, not A before it (A is no longer
copied). An instruction with destination A and a jump therefore jumps to the new A. No kernel does this
(all jumps use an empty destination); the reference model is `isahack_flags.py` (two lines changed).

| | NAND | DFF | native cores | T | ticks K1 / K2 / K3 / K4 |
|---|---|---|---|---|---|
| prefix carries (both) | 748 | 52 | 3,932 | 32 | 25,572 / 28,156 / 7,618 / 86,905 |
| + registered flags | 764 | 55 | **2,950** | **26** | 26,475 / 29,730 / 7,979 / 90,286 |

Ticks grow 3.5 to 5.6 percent (one tick per taken or untaken jump instruction), but each tick is 26 x 28 us =
0.73 ms against 0.90 ms: the kernels run about 15 percent faster and the CPU is 25 percent smaller. Passes
K1 to K4 lockstep and 30 fuzz programs (22,916 instructions; fuzz jumps have the A destination bit cleared,
since the old and new meanings differ). Mapper output: `sim/native_flags_results.txt`.
Total from the first NAND mapping: 10,761 cores at T = 84 to 2,950 at T = 26.
Remaining critical path: operand mux, adder prefix tree, function mux, output xor, then the A/D load mux.

## Where the 2,950 cores of the registered-flag CPU go (NATIVE_DETAIL / NATIVE_NOPAD in the mapper)

| part | cores | share |
|---|---|---|
| logic gates | 636 | 22% |
| NOT and constant-ONE cores | 47 + 24 | 2% |
| fan-out buffers (fan-out <= 2) | 302 | 10% |
| delay: from register and input outputs | about 250 | 8% |
| delay: end padding so every register input arrives at T | about 810 | 27% |
| delay: balancing reconvergent paths inside the logic | about 880 | 30% |

Detail: `sim/native_flags_detail.txt`. The end padding is the large, avoidable-looking piece: 6 sinks
carry 20 to 25 cores each, 12 carry 13 to 16, six 23 each (registers that mostly hold a value but still have
to circulate through a loop of length T, because a circulating bit costs T cores however little logic it has).

Experiment: skip the end padding (`NATIVE_NOPAD=1`, registers assumed to accept data whenever it arrives):
2,950 -> 2,139 cores (-811), at the same T = 26. For the prefix-carry CPU without registered flags it is
3,932 -> 3,093.

That is a lower bound, not a design: a register that accepts data at any phase needs a stored cell (the
13-core register bit of REGISTER.md, about 9 per bit with a shared write enable, 55 bits = about 500) written
and read at its own point in a multi-phase clock, and that clock and read timing have not been simulated.
Subtracting the cells and the hold muxes they replace (about 140 gates) the net gain is about 450 cores
(15 percent), possibly less. Worth doing only after the clock design (CLOCK.md) offers more than two phases.
Cheaper steps first: reduce buffers (302) by letting a core carry a third receiver winding where the
simulation allows it, and retiming reconvergent paths (880).

## Mapper search is saturated
Finer weight sweep (12 values of w) and 4, 10, 30 or 100 cuts kept per node (`NATIVE_CUTS`): the best result
stays 2,950 to 2,968 cores at T = 26 for the registered-flag CPU. Further gains must come from structure
(the circuit written differently, stored-cell registers, wider fan-out), not from the cut search.
