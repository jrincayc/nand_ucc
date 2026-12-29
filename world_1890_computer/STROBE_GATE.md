# Strobe gate: holding the CPU registers during a wait tick (2026-12-29)

Why it is needed: with the memory data register (MEMORY_LATENCY.md) a tick that uses read data is preceded by a wait tick in which the memory is read into the MDR and **nothing else may change**. The MDR, the wait flag and the write enable are ordinary logic. The 57 CPU registers are written once per tick by the tick strobe (CLOCK.md, REGISTER.md); in a wait tick that write must not happen.

## Design
Figure: `figures/strobe_gate.svg`.
* The wait rule `p` (state alone): st1, st2, st8, st16, or st4 with ir[12] = 1. `hold = p and not w and not reset`. `w` is a flag register: `w' = hold`, so the tick after a wait tick is a real tick.
* The register write strobes are two pulses per tick, at levels 16 and 26 (T): `sa`, `sb`, taken from the tick one-shot that the ring registers already need (CLOCK.md, about 40 cores; not counted in netlist_sim).
* **Two inhibit cores, `W16 = inhibit(sa, hold)` and `W26 = inhibit(sb, hold)`**, placed at levels 16 and 26. `hold` is computed from the state at tick start (level 5 or earlier) and carried by one delay chain to level 15 and on to level 25. A wait tick is a tick in which `hold` is ONE: the gate cores stay ZERO and the registers keep their values.
* Everything is logic cores: no relay, magnetic switch or power driver. (My earlier worry about a power gate in the strobe driver was wrong: the strobe is itself a logic pulse.)
* The reset tick always writes (`hold` contains `not reset`).

## What it costs (netlist_sim, `add_mdr.py` with `HOLD=0 GATE=1`, `run_mdr_netlist.sh`)
| | cores | T |
|---|---|---|
| MDR with ideal gated strobes (registers skip the write for free) | 3,216 | 26 |
| **MDR with the strobe gate as cores** | **3,230** (3,228 at memory 17) | **26** |
| MDR with logic hold in every register bit | 4,032 | 28 |
| memory read in the tick, R2 | 4,489 | 46 |

The gate is **14 cores** (2 inhibit cores and about 12 delay cores for the hold chain) and no extra level. All five kernels pass with the same final RAM and ARM log; a register is written in the simulation only if the gate core of its strobe level is ONE, and the wait-tick counts are unchanged (K4: 75,832 wait ticks).
Not counted (needed with or without the wait ticks, because every write already needs the strobe): the fan-out of the strobe to the register write controls. At level 16 there are 40 registers with 96 copy cores to write, at level 26 26 registers with 37 copy cores (copies of the MDR and the flag included): a binary tree of about 95 and 36 cores.

## Limits
* The register cells are assumed to hold their value when not written (ring cells, REGISTER.md: tested for the book core and with clock stops, not for the demo core and not with this gate). Their cost, about 9 cores per bit, is outside netlist_sim for every variant.
* The gate cores see the weak-ONE problem of inhibit gates (ANALOG.md): W16 and W26 each drive a tree root with at most two loops, one loop per inhibit winding as in the CPU run; not simulated analog.
* `hold` fans out to the MDR load mux, the write-enable gate, the flag and the two gates; the delay chain for all of them is in the 3,230.
* Timing: the strobe pulses must arrive at levels 15 and 25 exactly; the one-shot's taps are not designed.

## The tick one-shot that supplies the strobes (2026-12-29)
Design: a **ring of 26 delay cores**, one per clock phase, with one circulating ONE; the period is one tick (T = 26 phases). Stage s is clocked in phase A when s is even and B when odd. The outputs of stages 14 and 24 are the strobes `sa` and `sb` (levels 15 and 25) for the gate cores W16 and W26; those two stages each drive two loops (the next stage and the gate). The token is started by a write winding on stage 0, the same switch-written input as the demo's, which is also the power-up and resynchronisation action; the CPU's reset must be released at a known ring phase.
Simulation (`sdloop ring`, `sim/src/ring.rs`, results `sim/ring_results_n45*.txt`; 5 silicon diodes per loop, turns 12 / 2, 70 uH, 14 us phase, demo core, ideal current-pulse clock):
| clock | slow and fast corner | random builds, book spreads x1 / x1.5 |
|---|---|---|
| 30 units (3.4 At) | **fails**: the token drops to 0.11 at the first stage with two loops | not run |
| 34 units (3.8 At) | **fails**: the token falls to 0.48 at the tapped stage and dies a few stages later | not run |
| **45 units (5.1 At, the CPU's clock)** | 40 periods, 1,040 phases, no wrong core (worst ONE 1.00, worst ZERO 0.15) | 6 of 6 and 6 of 6 for 12 periods (worst ONE 0.97, worst ZERO 0.11) |
This repeats the whole-CPU finding (ANALOG.md): a sender with two loops needs the 45-unit clock. Small samples: 6 builds and 12 to 40 periods; the long-term failure rate of a ring that must never lose or double its token is not measured.
**Cost: 26 cores** (about 700 turns), so the CPU with MDR, strobe gate and one-shot is **3,256 cores at T = 26**. Three things are still outside every count: the strobe fan-out trees (about 95 + 36 cores), the ring register cells and their write controls (about 400 cores beyond the register copies already in the netlist; REGISTER.md and CLOCK.md), and any resynchronisation after a lost or doubled token. A lost token stops the machine (no register is ever written: fail-stop); a doubled token gives extra strobes and can corrupt silently, so the start action should clear the ring first. These costs are the same for the in-tick CPU, which needs the same one-shot and cells, so the 28 percent saving of the MDR design stands.
Rejected: a mechanical commutator for the strobes (a tick lasts 0.73 ms, about 1,400 per second), and a binary counter mod 26 in logic (about 80 cores, no better synchronised).

## Register cells and strobe trees counted (2026-12-29, `netlist_sim/cell_count.py`, `run_cells.sh`)
Until now no variant counted the register cells (the netlist only holds the logic and the register copies). Model, with the numbers of the code in `netlist_sim`:
* **Cell = the rung-1 register bit** (O, R, Q: 3 cores, plus an LD core that is a leaf of the strobe tree = 4 cores per cell). It was simulated as built with the demo core and 5 silicon diodes: at the CPU's 45 units and the BOM's 47 ohm probe the slow and fast corners pass, 8 of 8 random builds at book spreads and 8 of 8 at 1.5x for 100 cycles (`sim/rung1_n45_results.txt`). With the 4.7 ohm tap of the old default it fails, as BOM.md says.
* **Write latency 2 levels** (O and R, then Q): the strobes sit at levels 16 and T - 2 (`NS_CELL=2`).
* **Readers:** Q drives O and one root reader, so the readers of a register form a tree; a register with c readers per cell has its leaves at level 1 + ceil(log2 c). Registers with many readers get several cells (cells written in parallel from the same capture core and the same strobe tree). `NS_SRCLVL_FILE` sets the source levels.
* **Strobe trees:** the LD cores are the leaves; the internal nodes of the binary trees above them end at W16 and W26.

| readers per cell | sources at level | cells | netlist cores | T | all-in cores |
|---|---|---|---|---|---|
| 1 | 1 | 133 | 3,313 | 30 | 4,005 |
| **2** | 1 to 2 | 92 | 3,321 | **30** | **3,853** |
| 4 | 1 to 3 | 75 | 3,442 | 32 | 3,914 |
| any | 1 to 5 | 66 | 3,460 | 32 | 3,883 |
All-in = netlist + 4 per cell + reader-tree internals + strobe-tree internals + the 26-core ring. Memory read 17 levels (R5).
The same count for the CPU with the memory read inside the tick: **4,914 cores at T = 50** (R5; 4,726 at T = 48 with R2).

**Corrected comparison.** MDR CPU 3,853 cores at T = 30, against 4,914 at T = 50: **1,061 cores fewer (22 percent, not the 28 percent counted before the cells)**, and K4 takes 166,118 x 30 = 4.98 M levels (139 s at 28 us) against 90,286 x 50 = 4.51 M (126 s): **10 percent slower**. The cell write latency and the reader trees add 4 levels to the MDR design (T 26 to 30) and 2 to the in-tick one. Whole computer: 3,853 + 1,352 + 335 + 576 + 4,352 + 2,304 = about 12,770 cores, against 13,830 in-tick. The earlier 12,150 omitted about 620 cores of cells and trees.
Not done: the cell netlist is counted, not simulated inside the CPU netlist (the cells recirculate; the acyclic netlist model cannot hold them); the register write control for the MDR flag and the write enable timing at the strobe are as in the abstract model; analog check of the W gates and the strobe trees at 45 units.

## Decision 2026-12-29: MDR is an optional core-saving technique, not the baseline
The shop computer needs about 180 instructions per second (SHOP_COMPUTER_NEEDS.md) or it misses command deadlines. Estimated rates at 28 us per level: in-tick CPU (T = 50) about 240 instr/s, MDR CPU (T = 30, 1.84x ticks) about 215 instr/s. The estimate assumes about 3 ticks per instruction and is unmeasured. At 215 the margin over 180 is 19 percent; at 240 it is 33 percent, and a lower real ticks-per-instruction would shrink both. The 22 percent core saving (3,853 vs 4,914 cores) is not worth that margin, so **the baseline stays the faster in-tick CPU (memory read inside the tick, R2/R5)**. The MDR, strobe gate, tick ring and cell designs stay documented here as a technique to use if cores become the binding limit and the instruction rate has margin. Consequence: the R5 rope read budget of 17 levels fits only with the MDR, so the ROM decision must be revisited for the in-tick CPU (open).
