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
