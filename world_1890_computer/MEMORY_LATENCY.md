# Memory read latency in clock levels (for netlist_sim)

A level is one core stage: one clock phase, 28 us in the working design (17.9 kHz, CLOCK.md). Latency is counted from the level at
which the address is ready (A = 4 in the Hack-vN netlist) to the level at which the read data sits in a logic core. This is
a budget from the existing designs, **not simulated end to end**; the numbers are the ones netlist_sim takes as `mem=`.

## Rules used
- NOT = 1 level. A 2-input AND/OR of n literals = ceil(log2 n) levels. Fan-out <= 2 per loop: a line that must reach m
  cores through a buffer tree costs ceil(log2(m/2)) levels (ROM.md).
- The word core's own AND of its row and column select lines (two sub-threshold input windings) costs no extra level.
- A 12 to 25 us read pulse fits in one 28 us phase.
- The read data ORs the ROM, RAM and ARM-window outputs: 1 level.

## RAM, 256 x 8, word-organised metal cores (RAM_LSM.md, SENSE.md)
| stage | levels |
|---|---|
| address complement | 1 |
| 4-bit predecode (16 row lines, 16 column lines) | 2 |
| line driver cores (0.3 to 0.6 A) | 1 |
| select core read through the diode matrix; sense winding gets the pulse | 1 |
| sense chain S0, S1, S2, S3 (S3 is a logic core) | 4 |
| OR with the other memories | 1 |
| **total** | **10** |

## ROM, 8 KiB
| stage | R2 (4,096 x 16, germanium) | R3 style (weak diodes, 16 words per bit line) |
|---|---|---|
| address complement | 1 | 1 |
| predecode (6 + 6 bits, or 7 + 6) | 3 | 3 |
| fan-out of a predecode line to 64 (or 128) word cores | 5 | 6 |
| word core set (AND of row and column) | 1 | 1 |
| read: word core drives the receivers | 1 | 1 |
| combine the receivers of a bit | byte select 2 | OR tree over 512 receivers: 9 |
| OR with the other memories | 1 | 1 |
| **total** | **14** | **22** (about 23 with a longer fan-out) |

R4 (2 KiB, 11 address bits) would be about 11 to 12 levels.

## What it does to the CPU (netlist_sim, 3 write strobes, cloning on, k = 4, w = 8)
| memory | levels | cores | T |
|---|---|---|---|
| none (old assumption, address and data in no time) | 0 | 3,085 | 30 |
| RAM only | 10 | 3,825 | 40 |
| ROM R2 | 14 | 4,308 | 44 |
| ROM R3 style | 23 | 4,906 | 54 |

The tick time is T x 28 us: 1.2 ms for R2 (K4 at 90,286 ticks is about 111 s), 1.5 ms for R3. The instruction fetch comes from the ROM
in every instruction, so the ROM latency, not the RAM latency, sets the tick in this one-port netlist.

## Alternative: take the memory out of the tick loop (estimated, netlist not changed)
The address is a function of the registers only, so a read can be issued in one tick and latched into an 8-bit memory data
register (MDR) at the end of that tick; the next tick starts with the data at level 0. Cost: a wait tick before every tick
that uses the read data, plus about 8 register bits.

Measured with `NS_PROBE=1` (flip every read-data bit and see whether a register or the write changes): the read data is used in
**86 % of K1, 88 % of K2, 89 % of K3 and 84 % of K4 ticks** (K4: 75,832 of 90,286). So the wait ticks add about 84 to 89 % more ticks.

| | in-tick memory, R2 | in-tick, R3 style | MDR with wait ticks |
|---|---|---|---|
| CPU cores | 4,308 | 4,906 | about 2,840 + about 100 for the MDR |
| T (levels) | 44 | 54 | 26 (28 if the R3-style read is 27 levels) |
| ticks, K4 | 90,286 | 90,286 | about 166,100 |
| K4 time at 28 us per level | 111 s | 137 s | about 121 s |

The MDR variant saves about 1,400 cores against R2 and about 2,000 against the R3-style ROM, for 9 percent more time against R2 and
12 percent less against R3 style. Its read has to fit one wait tick: R2 (18 levels from address) and R3 style (27 levels) fit in
T = 26 to 28. It needs an ISA / netlist change (an MDR, a wait state in the tick sequence) and is not done; the numbers
are estimates, the 2,838-core row is the real mapper result with read data at level 0.


## Memory data register with wait ticks: measured (2026-12-29, `netlist_sim/run_mdr.sh`, `runs/mdr_results.txt`)
The MDR is now in the tick loop of `netlist_sim` (`NS_MDR=always|cmp|pred`, built with `NS_R0=1` so read data enters at level 0). In a wait tick no register or memory
write changes; the memory read of the current address is latched into the 8-bit MDR; the next tick takes its read data from the MDR.
All five kernels give the same final RAM and ARM log as before (PASS) for the three rules below. A rule that waits too little is caught: a state-only rule that left out one
state failed K1, K2, K3 and K5fast.

| wait rule | what it needs | wait ticks, K4 | ticks, K4 (of 90,286) | passes |
|---|---|---|---|---|
| always | one toggle flip-flop | 90,286 (+100 %) | 180,572 | all 5 |
| cmp (wait unless address = MDR tag, no write since) | a 13-bit tag and comparator, about 60 to 80 cores | 84,192 (+93 %) | 174,478 | all 5 |
| **pred (state only)** | one-hot state st1, st2, st8, st16, or st4 with ir[12] = 1 | **75,832 (+84 %)** | **166,118** | all 5 |

`pred` equals the oracle count of the earlier estimate: read data is used in states st1 and st2 (instruction bytes), st8 and st16 (always), never in st32, and in st4 exactly when
ir[12] = 1 (35,557 of 35,557 ticks with ir[12] = 1, 0 of 29,810 with it 0, over K1, K3, K4, K5fast). So the rule is a function of six state bits and one instruction bit: about 6 to 8 cores.
Other kernels: +86.4 % (K1), +88.2 % (K2), +88.6 % (K3), +88.9 % (K5fast).

CPU size (stats.total of the physical netlist; k = 4, w = 8, same builder as the table above):
| | in-tick, ROM R2 (14 levels) | in-tick, R3 style (23) | MDR |
|---|---|---|---|
| CPU cores | 4,489 | 5,157 | **2,947** + MDR |
| T (levels) | 46 | 54 | 26 (28 for R3 style: address at level 5 plus 23 = 28) |
| K4 levels | 4.15 M | 4.88 M | 4.32 M (T 26), 4.65 M (T 28) |
| K4 time at 28 us | 116 s | 137 s | **121 s**, 130 s |

So the MDR saves about 1,450 cores (32 percent, and the same fraction of the CPU's turns, about 100,000) against R2 for 4 percent more machine time, and about 2,100 cores and 5 percent less time against R3 style.
(These numbers replace the older 4,308-core and 2,840-core estimates above: the CPU in `netlist_sim` is now 4,489 at R2.) Reads must fit one tick: the ROM read must be ready 21 levels after the address (T 26 minus 5), which R2 meets and R3 style does not.

**Cost of the MDR itself (estimate from REGISTER.md, not built):** 8 data bits at about 9 cores per bit with shared write control = about 70 cores, plus the wait flip-flop and the `pred` rule = about 10, plus one core to suppress the memory write in a wait tick: **about 90 cores**.
**Two ways to hold the registers in a wait tick, not simulated:** (a) do not pulse the register write strobes (levels 16 and 26) in a wait tick: no logic cores, but the strobe drivers need a gate controlled by the wait core, which in 1890 parts is a relay or magnetic-amplifier switch not counted anywhere yet; (b) a hold path in every register bit (about 3 cores per bit, 55 bits, about 165 cores and 1 or 2 levels of T). Even with (b) the MDR CPU is about 3,200 cores.
What this does not cover: the ISA fetches an instruction as two bytes; a 16-bit wide MDR (the ROM words are 16 bits) would remove most wait ticks of st2, an ISA and ROM-interface change that is not made.


## R5 rope ROM read budget with the MDR (2026-12-29, budget from ROM.md and MATRIX.md, not simulated end to end)
| stage | levels |
|---|---|
| address complement | 1 |
| 6-bit row decode and 6-bit column decode (AND of 6 literals) | 3 |
| line driver cores (0.5 to 0.85 A pulse) | 1 |
| select pulse resets the rope core; its 16 sense wires set the S0 cores | 1 |
| S0 read by a reset pulse, S1, S2, S3 (S3 is a logic core), as the RAM sense chain | 4 |
| OR of the 16 groups per bit | 4 |
| byte select (16-bit word to 8 bits) | 2 |
| OR with RAM and ARM window | 1 |
| **total** | **17** |
The restore (set pulse on the row, 12 us, two levels after the S0 read) runs inside the same tick and does not add to the read time.
With the MDR the read must be ready 21 levels after the address (T = 26, address at level 5): **R5 fits with 4 levels spare; in the in-tick design it would cost T = 5 + 17 + the rest, about 46 to 50 (4,489 to 4,739 cores)**. The select-matrix drivers are the least certain stage (one level is assumed for a power pulse of 12 us; MATRIX.md).


## MDR and register hold built into the netlist (2026-12-29, `netlist_sim/add_mdr.py`, `run_mdr_netlist.sh`, `runs/mdr_netlist_results.txt`)
`add_mdr.py` adds to the Hack-vN flags netlist: 8 MDR flip-flops (the CPU reads these, not the rdata inputs), a wait flag, the wait rule (st1, st2, st8, st16, or st4 with ir[12], and not already waiting), the write enable gated by "not hold", and optionally a hold mux in front of every one of the 57 CPU registers. The memory read arrives at the MDR's input mux (`mem` levels after the address). All five kernels pass with the same final RAM and ARM log, and the wait-tick counts are the ones above (K4: 75,832 wait ticks, 166,118 ticks). Both memory latencies were run (14 = R2, 17 = R5 rope budget); the read data enters at level 19 or 22 and T does not change.

| variant (k = 4, w = 8) | cores (stats.total) | T | K4 levels | K4 at 28 us | kernels |
|---|---|---|---|---|---|
| in-tick memory, R2 (14 levels) | 4,489 | 46 | 4.15 M | 116 s | pass |
| **MDR, gated register strobes** (`HOLD=0`, `NS_GATED=1`) | **3,216** | **26** | 4.32 M | **121 s** | pass |
| MDR, logic hold in every register bit (`HOLD=1`) | 4,032 | 28 | 4.65 M | 130 s | pass |

So the estimate of 2,947 + about 90 was low: the MDR, wait flag, wait rule and write gating cost **269 cores** (3,216 against 2,947), mostly delay padding and fan-out copies for the wait signals, not the 8 data cores. The **logic hold costs 816 cores more (not 165) and 2 more levels** of T, because the hold signal fans out to 66 multiplexers and arrives late. With logic hold the saving against in-tick R2 is only 457 cores (10 percent) and the machine is 12 percent slower. **The saving of about 1,270 cores (28 percent) needs gated strobes**: the 57 CPU registers must not be written in a wait tick, i.e. the write strobe of each register (levels 16 and 26) is pulsed only when the wait core says no wait. With ring registers (REGISTER.md) the strobe is already a separate clock winding, so this is a switch in the strobe driver rather than logic; its parts (a relay, or a magnetic amplifier, or a second driver per strobe string) are not designed or counted. The simulation models it by not capturing the 57 registers in a wait tick; the MDR and wait flag still capture.
Whole computer: with gated strobes about 3,216 + 1,352 + 335 + 576 + 4,352 + 2,304 = 12,135 cores; with logic hold about 12,950; in-tick 13,658 (MEMORY_MAP.md).

**Strobe gate designed and simulated as cores (STROBE_GATE.md):** the gate is logic, not a power switch: two inhibit cores (strobe and not hold) at the two strobe levels plus a delay chain for `hold`, 14 cores in all, no extra level. CPU with MDR and strobe gate: **3,230 cores at T = 26**; all kernels pass (`runs/mdr_gate_results.txt`). This supersedes the remark above that the gating hardware is not designed. Whole computer about 12,150 cores.

**Corrected 2026-12-29 (STROBE_GATE.md, last section):** with register cells, reader trees and strobe trees counted for both designs, the MDR CPU is 3,853 cores at T = 30 against 4,914 at T = 50 in-tick: 22 percent fewer cores, 10 percent more machine time (K4 139 s against 126 s at 28 us), not the 28 percent and 4 percent above.

## Decision 2026-12-29: MDR is an optional core-saving technique, not the baseline
The shop computer needs about 180 instructions per second (SHOP_COMPUTER_NEEDS.md) or it misses command deadlines. Estimated rates at 28 us per level: in-tick CPU (T = 50) about 240 instr/s, MDR CPU (T = 30, 1.84x ticks) about 215 instr/s. The estimate assumes about 3 ticks per instruction and is unmeasured. At 215 the margin over 180 is 19 percent; at 240 it is 33 percent, and a lower real ticks-per-instruction would shrink both. The 22 percent core saving (3,853 vs 4,914 cores) is not worth that margin, so **the baseline stays the faster in-tick CPU (memory read inside the tick, R2/R5)**. The MDR, strobe gate, tick ring and cell designs stay documented here as a technique to use if cores become the binding limit and the instruction rate has margin. Consequence: the R5 rope read budget of 17 levels fits only with the MDR, so the ROM decision must be revisited for the in-tick CPU (open).

## R5 ROM for the in-tick CPU (the baseline), decision 2026-12-29
Earlier text said R5 "fits only with the MDR". More exactly: it fits the in-tick CPU too, at a cost of 3 levels over R2 in the netlist mapper. All-in counts from `netlist_sim/cell_count.py` (register cells, reader trees, strobe trees counted, `data/hackvn_flags`):
| ROM read latency (levels after address) | T | CPU cores (best cell layout) |
|---|---|---|
| 14 (R2, germanium only) | 48 | 4,726 |
| 17 (R5 rope budget) | 50 | 4,914 |
Cost of R5 against R2 in the CPU: **+2 levels of T (about 4 percent slower) and +188 cores**. Rate at 28 us per level and about 3 ticks per instruction (estimate): R2 about 248 instr/s, R5 about 238 instr/s, both above the 180 instr/s the shop needs (SHOP_COMPUTER_NEEDS.md), margin about 32 percent for R5. The ROM itself: R5 about 4,500 cores against about 13,000 for R2, and R2 needs germanium diodes (no Cu2O). So **R5 stands for the in-tick CPU**: net about 8,300 cores fewer in the whole computer for 4 percent speed. The 17-level budget has no spare level in the in-tick design (T already includes it); the stage list in MEMORY_LATENCY.md is the place to trim (byte select 2 levels, 16-group OR 4 levels) if the row driver needs an extra level. If the Cu2O experiment shows the select discs cannot take the pulse, the fall-back R4 (2 KiB ROM plus tape streaming, about 6,650 cores) applies and the read budget must be redone.

## Measured instruction rate (2026-12-29, kernel tick and instruction counts from `netlist_sim/data/K*.prog.txt` and README.md)
At 28 us per level. MDR wait-tick increases from MEMORY_LATENCY.md (pred rule; K4 uses the exact +84 %, the others are the always-wait-class figures measured per kernel).
| kernel | ticks | instructions | ticks/instr | in-tick R5 (T 50) instr/s | MDR (T 30) instr/s |
|---|---|---|---|---|---|
| K1 | 26,475 | 9,929 | 2.67 | 268 | 240 |
| K2 | 29,730 | 10,686 | 2.78 | 257 | 227 |
| K3 | 7,979 | 2,784 | 2.87 | 249 | 220 |
| K4 | 90,286 | 34,529 | 2.61 | 273 | 247 |
| K5 | 671,636 | 252,130 | 2.66 | 268 | n/a |
| K5fast | 220,127 | 80,712 | 2.73 | 262 | 231 |

Ticks per instruction are 2.6 to 2.9, not the 3 assumed before, so the earlier estimates (240 and 215 instr/s) were about 10 percent low. The in-tick R5 CPU runs **249 (K3) to 274 (K4) instr/s**, 38 to 52 percent above the shop's 180; the MDR variant would run about 220 to 247, 22 to 37 percent above. The decision to keep the in-tick CPU stands (the user's call, with more margin than first stated for the MDR). Caveat: kernels are test workloads, not the shop control program (SHOP_COMPUTER_NEEDS.md); the real rate depends on its instruction mix.
