# netlist_sim: layer 1 of the computer simulation

Dependency-free Rust. Takes the registered-flags Hack-vN NAND/DFF netlist, maps it to inhibit/OR cores, builds the explicit
physical core netlist, checks it, and runs programs on it with a memory model.

    cargo build --release
    ./target/release/netlist_sim run data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt \
        data/K1.prog.txt data/K2.prog.txt data/K3.prog.txt data/K4.prog.txt      # options: k=4 w=40 mem=6
    NS_NOREPL=1 ...   no replication of register / input cores
    NS_NOLEGAL=1 ...  old counting model (fan-out and levels not made legal; no netlist, counts only)
    NS_R0=1 ...       read data arrives at level 0 (old assumption)

`isa_additions/export_netlist_sim.py` (run in `isa/` with `PYTHONPATH=..:.`) writes `data/`: the netlist, the interface (bus and
output wire numbers) and one package per kernel (ROM, RAM, and the reference tick count, final RAM and ARM log from the Python
netlist run).

## What it builds
- `mapper.rs`: the cut-based inhibit/OR mapper of `sim/src/nativemap.rs`, returning the flat logic-core netlist. Read data
  enters at the level where the memory answers, so the mapper sees the real arrival times.
- `phys.rs`: the explicit physical netlist.
  - Every core has at most two loops out. A value needed j levels after it is made comes from a fan-out tree of delay cores whose
    layer j holds at most 2^j copies. If a consumer would need a wider layer, the consumer (and its cone) moves one level later.
  - Register and input cores can be replicated (each copy written from the capture tree at the end of the tick).
  - NOT = inhibit(ONE, x); one ONE core serves two NOTs.
  - `check()` verifies that every input sits exactly one level below its core and that no core drives more than two loops.
- `main.rs`: the memory model (13-bit address, RAM / ARM window / ROM as in `isa/common.py`), the tick loop and the checks.

## Results
- Structure checked; 12,800 random vectors: every register input and output equals the NAND netlist.
- **All four kernels pass**: K1 26,475, K2 29,730, K3 7,979, K4 90,286 ticks, the same tick counts, final RAM and ARM log as
  the Python netlist run (`data/run_final.txt`).
- Size of the CPU, 6-level memory, one step at a time (k = 4, w = 8 unless noted):

| model | cores | T (levels) |
|---|---|---|
| old counting model (fan-out not made legal, read data at level 0) | 2,529 | 26 |
| real fan-out <= 2 trees, registers and inputs replicated, 6-level memory in the loop | 4,818 | 44 |
| + clone high-fan-out cores (up to 8 copies, `NS_CLONE`) | 4,192 | 36 |
| + registers written when their value is ready on a 16-level strobe grid (`NS_QUANT`, 3 strobes) | **3,414** | **36** |

- Not helpful: a fan-out penalty in the mapper (`NS_PEN`) changes nothing once cloning is on. The fan-out is concentrated in about
  18 cores (one core at level 1 drives 51 loops), so cloning those beats better cut choice.
- Sensitivity to the memory latency (levels from address ready to read data), final configuration:

| memory | 0 | 4 | 6 | 10 | 16 |
|---|---|---|---|---|---|
| cores | 3,085 | 3,306 | 3,414 | 3,825 | 4,454 |
| T | 30 | 34 | 36 | 40 | 46 |

  Each memory level costs about 100 cores and one level of T, so the ROM and RAM read path must be designed for latency.
- Register write strobes: 1 level (T) costs 4,192 cores; 3 levels 3,414; 5 levels 3,382; 12 levels 3,272; 19 levels 3,264.
  Three strobes are enough. This relies on ring registers that can be written at any level (`REGISTER.md`); that is not
  simulated here.
- A 36-level tick at 28 us is 1.0 ms (0.73 ms for the old count); K4 would take about 91 s of machine time.

- Real memory latencies (`MEMORY_LATENCY.md`): RAM 10 levels, ROM R2 14, ROM R3 style 23. CPU at those: 4,105 / 4,308 / 4,906 cores at T = 42 / 44 / 54 (the table above used a 6-level placeholder).

## Not done yet
- The memory latencies are budgets from the existing designs, not simulated; a memory data register with wait ticks takes them out of T: DONE 2026-12-29 (`NS_MDR=always|cmp|pred`, `run_mdr.sh`, MEMORY_LATENCY.md last section): all kernels pass, 2,947 cores at T = 26 instead of 4,489 at T = 46 (R2), 4 percent more machine time; the MDR, wait rule and register hold are in the netlist too (`add_mdr.py`, `run_mdr_netlist.sh`): 3,230 cores at T = 26 with the strobe gate built as cores (`GATE=1`, `../STROBE_GATE.md`), 4,032 at T = 28 with logic hold.
- Cloning adds about 100 cores of logic; whether a cloned core is practical (its inputs then drive more loops) is checked
  structurally (fan-out <= 2) but not electrically.
- Layer 2 (per-core parameters, diode models, failures drawn from the `sdloop` pass tables) and layer 3 (placement and
  the ROM and RAM planes) are not started.
- Only the Hack-vN flags netlist is wired up; ACC8 has no interface file yet.

## Layer 2 start: stuck-at fault injection
`NS_FAULT=p NS_SEED=s` makes each physical core stick at 0 or 1 (half each) with probability p. K3 (7,979 ticks), 20 seeds per rate,
CPU of 3,364 cores (k=4, w=8, mem=6):

| p per core | expected stuck cores | K3 passes |
|---|---|---|
| 1e-4 | 0.34 | 15/20 |
| 3e-4 | 1.0 | 6/20 |
| 1e-3 | 3.4 | 0/20 |
| 3e-3 | 10 | 0/20 |

Pass rate is close to exp(-expected faults) (0.71, 0.37), so almost every stuck core is fatal for this program: the netlist has
little redundancy. Reading: an individual core must have a lasting defect rate of order 1e-5 or better, or defective cores must be
found and replaced (plug-in core modules, a tester that steps a known program) before the machine is trusted. Stuck-at only; real
failures from tolerance spreads (sdloop pass tables) are not injected yet. Memory arrays are not covered.

### Per-type fault model (`NS_X=x`)
`NS_X=x` sets each core's stuck-at probability from the fitted gate tails (TOLERANCES.md): probit z = a + b x with NOT
(-5.149, 1.842), inhibit (-5.3, 1.908), OR and delay buffers (-5.86, 2.009). `NS_SEED` picks the draw. K3 on the 3,364-core CPU,
40 seeds each:

| x | expected stuck cores | chance of no stuck core | K3 passes |
|---|---|---|---|
| 0.75 | 0.05 | 95 % | 39/40 |
| 1.0 | 0.34 | 71 % | 30/40 |
| 1.25 | 2.0 | 13 % | 9/40 |

The pass counts follow the no-fault chance closely (a few extra passes at x1.25 are faults the program never exercises). With
per-type rates the CPU is better than with the uniform 4e-4 of TOLERANCES.md: most cores are OR and delay buffers, which fail
less often than inhibit and NOT gates.

## 14-bit address, 256 B RAM (MEMORY_MAP.md)
`isa/nl_hackvn_flags.py` now has `AW` (env `NL_AW`, default 13): PC and A are AW bits and the A-instruction immediate is the low
byte plus `AW-8` bits of the high byte (an A-instruction has 15 free immediate bits). `data/` is regenerated with `NL_AW=14`.
Machine model: RAM below `NS_RAM` bytes (default 4080, the old map), arm window at 0x0FF0-0x0FFF, ROM at 0x1000-0x2FFF, rest unmapped.

| | 13-bit (mem=6) | 14-bit |
|---|---|---|
| ticks K1 / K2 / K3 / K4 | 26,475 / 29,730 / 7,979 / 90,286 | identical |
| cores, T (mem=6) | 3,414, T=36 | 3,610, T=38 (address ready at level 5 instead of 4) |

With `NS_RAM=256`: K1 and K4 pass; **K2 and K3 fail** because they use RAM above 256 B. Highest RAM byte touched (read from the Python
reference run): K1 19, K4 50, K2 590, K3 835 (K3 has initial data up to byte 775). So the 256 B target holds for K1 and K4 only; K2 and
K3 need about 600 B and 840 B, or must be rewritten (buffers streamed from tape).

## K5: Huffman decode (workloads/huff)
`data/K5.prog.txt`: the R6 `huff.asm` decoder run on 600 symbols. 252,130 instructions, 671,636 ticks, 33 bytes of RAM, 891 bytes of ROM.
Passes with `NS_RAM=256` at mem=6 (3,610 cores, T=38) and mem=14 (4,489 cores, T=46). About 12 to 14 minutes of computer time at 28 us per level.
K5fast: the tuned decoder, 220,127 ticks (80,712 instructions) for the same 600 symbols, 10 B of RAM, 3.05x fewer ticks than K5. PASS with `NS_RAM=256` at mem=6 and mem=14.

## Memory built from cores (Layer 3)
`NS_MEMCORES=1` routes memory through `data/mem/memsel` and `memout` (generated by `isa_additions/gen_memsel.py`), `NS_MEMTEST=1`
checks all reads. `netlist_sim comb NETLIST IFACE` maps a combinational block alone. See `../MEMORY_MAP.md`.

RAM select (2026-12-27): `memsel` outputs `ramcol[y]` as "RAM region AND NOT column y selected" (anticoincidence, RAM_LSM.md); the memory model in `src/main.rs` takes word (x, y) when `ramrow[x]` is on and `ramcol[y]` is off. K1 and K5fast PASS at mem=16 with `NS_MEMCORES=1 NS_MEMTEST=1 NS_RAM=256`.

## Layer 2: analog run

`NS_ANALOG=1` runs the sampled ticks through an analog model of every core and loop (`src/analog.rs`); see `ANALOG.md`.
Closed-loop recommended configuration: `./run_closed_loop.sh SEED [SPREAD] [TICKS]` (one loop per inhibit winding, 5 diodes, clock 45 units). Single-gate test: `./target/release/netlist_sim inhtest` (`NS_ATWO=1`, `NS_ASPLIT=1`).
Mapper option `NS_RESTORE=1|2|3` inserts restoring delay cores after inhibit/NOT outputs (not needed after the fix; sizes in ANALOG.md).
