> Status 2026-12-28: this is the FIRST count, an upper bound with direct mapping. Later numbers: native inhibit/OR mapping 4,555 cores at T = 38 (NATIVE_MAP.md), registered flags 2,950 at T = 26 (NATIVE_CARRY.md),
> and the explicit physical netlist of netlist_sim/ with real fan-out and a 6-level memory in the loop: 3,610 cores at T = 38 (with the memory latency budgets of MEMORY_LATENCY.md, 4,105-4,906 cores at T = 42-54).
> The whole-CPU analog run (netlist_sim/ANALOG.md) found that the CPU needs a restoring stage after each inhibit/NOT (about 520 more cores, not in any count here). The speed paragraph below assumes the 28 us phase and T = 84;
> with the demo's 14 us phase and T = 38 a tick is 38 x 14 us = 0.53 ms by arithmetic (not simulated for timing). "A check that the mapped network works" at the end is now done in netlist_sim (digital kernels, analog layer).

# First core count for a whole computer: Hack-vN mapped onto inhibit/OR cores

Tool: `sim/src/netcount.rs` (`sdloop chain count <netlist> [raw]`, dependency-free Rust), output `sim/count_results.txt`.
Inputs: the existing nandgen netlists `isa/hackvn_cpu_level2.netlist.txt` (705 NAND + 52 DFF, 9 inputs) and `isa/acc8_cpu_level2.netlist.txt` (1203 NAND + 62 DFF).

## Method (an upper bound: direct mapping, not optimised)

- One gate = one core = one clock phase. Gates available: inhibit (a and not b), OR; NOT x = inhibit(ONE, x).
- NAND(a,b) = OR(NOT a, NOT b): 3 cores, depth 2, two ONE inputs. NAND(x,x) = NOT: 1 core, depth 1.
- Two peepholes ("opt"): NAND(NOT x, NOT y) = OR(x,y); NOT(NAND(a,b)) = AND(a,b) = inhibit(a, inhibit(a,b)) (3 cores with a delay core).
- A flip-flop is not a separate part. The state bit circulates through its next-state logic as a wave, as in the ring memory: every register loop has the same length T phases (T even, the longest path). This is exactly what the register bit and the clock-stop tests relied on (state kept as flux between phases).
- Every path is balanced with delay (pass) cores so that all inputs of a gate arrive at the same phase. Delay chains are shared per source. A core drives at most two receivers (fan-out rule from the adder study); more needs buffer cores. A constant-ONE core serves two NOT inputs.
- Not counted: memory (RAM, ROM, tape), the memory access delay, clock strings and rectifiers, input/output drivers, and the tape reader.

## Results

| Netlist | Mapping | Gate cores | Delay cores | Fan-out buffers | ONE cores | Total cores | T (phases) |
|---|---|---|---|---|---|---|---|
| Hack-vN | raw | 1899 | 8540 | 244 | 651 | 11,334 | 90 |
| Hack-vN | peephole | 1847 | 8071 | 242 | 601 | **10,761** | 84 |
| ACC8 (parallel, 8-bit) | raw | 3127 | 13,433 | 423 | 1083 | 18,066 | 106 |
| ACC8 | peephole | 2925 | 11,480 | 424 | 844 | 15,673 | 88 |

Speed: one CPU tick = T phases. Hack-vN with T=84: 17.9 kHz clock (28 us phase): 2.35 ms per tick, 425 ticks/s; 35.7 kHz: 850 ticks/s; 8.9 kHz: 213 ticks/s. An A-instruction takes 2 ticks, a C-instruction 3, AP 4 (HACK_VN.md), so about 100 to 200 instructions per second at 17.9 kHz.

## What this says

1. **Delay balancing is 75% of the cores.** Only about 1850 cores do logic; about 8000 hold a signal back so that it arrives at the right phase. A wave-pipelined design with one long loop is expensive for a netlist with a long and uneven critical path (84 gate depths for a loop that most signals do not need).
2. The part count is not the bits count: the netlist is about 1.2 kB compressed, but the cores and diodes are 10k to 16k physical parts, each with a diode, windings and a drive winding in a string. The bits-of-description view is helped by regular structure; the build-effort view is not.
3. Speed is low but probably enough for control logic: about 100 to 200 instructions/s. The axis pulse counting (600 pulses/s) must be done by dedicated counters, not software polling (as already assumed in BRAINSTORM.md).
4. ACC8 is not better than Hack-vN here (15.7k against 10.8k cores) even though both are NAND designs of similar capability.

## Where the count can come down (not done)

- A better mapping: use inhibit/OR natively. Done in NATIVE_MAP.md: 4,555 cores at T = 38 for Hack-vN (6,701 for ACC8). The gain came mostly from the shorter critical path, which cut the delay cores.
- Reduce the critical path (carry lookahead or shorter ripple chains) so T falls: delay cores scale with T times the number of live signals.
- Allow different loop lengths (a register with its own hold gate and a slower clock phase) so short paths need no balancing: costs a hold circuit per register bit (the register bit measured in REGISTER.md is about 9 cores), only 52 of them here.
- Bit-serial CPU: fewer gates, 8x more ticks per instruction; delay cores go down roughly with the number of signals in flight.
- The DC-bias ONE (a bias winding on each NOT core rather than ONE cores) would save about 600 cores; not simulated.

## What is NOT in this number

- Memory. 4 KiB of RAM is 32,768 bits. As register-bit rings (9 cores each) that is about 295,000 cores, so RAM must be a core plane (one core per bit, coincident current, 32,768 cores plus sense), which has not been simulated and which MATERIALS_1890.md and BRAINSTORM.md flag as the weak point (sense signal without transistors). The program should be on tape or cards, with a small loader.
- The clock network: about 8 to 30 strings of about 20 to 40 cores each (CLOCK.md) per 1000 cores, so about 100 to 400 chokes, capacitors and rectifier pairs for 10,761 cores.
- Memory access latency in the tick (rdata is treated as available at phase 0, which is optimistic).
- A check that the mapped network actually works: this is a count, not a simulation of the CPU. The gates and fan-out rules were simulated separately (GATES.md, ADDER.md).
