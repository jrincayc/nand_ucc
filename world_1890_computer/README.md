# World_1890-A computer

The controller for the World_1890-A replicator (TECH_GAPS.md items G1, G2, G16, G17).
Technology rule: nothing newer than 1975, built from 1890s stock and processes.

- BRAINSTORM.md : options for logic, diodes, cores, clock power, memory and verification.
- MATERIALS_1890.md : what is available, processes needed, external storage.
- MEYERHOFF_NOTES.md : unverified notes from the 1960 book.
- MODEL.md : the equations and circuits the simulator solves.
- TOLERANCES.md, RECTIFIERS.md, experiments/EXPERIMENT_COPPER_OXIDE.md : spreads, diode data, a copper oxide test.
- GATES.md, ADDER.md : inhibit/OR/NOT gates, fan-out, the full adder (SVGs included).
- MEMORY.md, REGISTER.md : the two-core ring and the 13-core register bit.
- CLOCK.md : drive waveform, frequency, finite source impedance.
- COUNT.md : core count for a whole CPU (10,761 cores for Hack-vN from NAND).
- NATIVE_CARRY.md : prefix-carry ALU and incrementer; Hack-vN 3,932 cores T 32; with registered flags 2,950 cores T 26.
- WINDING.md : turns, wire and winding machines: about 216,000 turns, 1.8 km of wire for Hack-vN plus RAM.
- SYSTEM_SIZE.md : CPU + 256 B RAM + 8 KiB ROM + tape: about 31,000 cores, ROM 80 percent; ROM options.
- OPEN_ITEMS.md : what is still open for the computer.
- NATIVE_MAP.md : native inhibit/OR remap of the CPU: 4,555 cores, T = 38 (Hack-vN); 6,701 (ACC8).
- MEMORY_PLANE.md, SENSE.md : coincident-current plane numbers; the sense chain.
- ROM.md : diode-matrix ROM (MCROM), first estimate.
- CORES.md : what the cores can be made of (tape, plated wire, ferrite) and how poor they may be.
- experiments/ (all hardware experiments, SAFETY.md, BOM.md): see experiments/README.md
- experiments/EXPERIMENT_CORE_CREEP.md : home experiment: does a square-loop core creep under repeated sub-threshold pulses?
- RAM_LSM.md : word-organised metal-core RAM (256 x 8), simulated: signals, windows, count.

Status (2026-12-19): gates, adder, memory, register, clock, CPU count and a working
sense chain (germanium) are simulated. Copper-oxide sense chain, ROM and the
CPU itself are open.

## Code
Compiled code in this project is Rust, dependency-free where possible, unless
there is a compelling reason otherwise.

* `sim/` -- the `sdloop` simulator (`cargo build --release`, then `sdloop chain <name>`;
  the names are listed in `sim/src/main.rs`). Result files are `sim/*_results.txt`
  and `sim/sense_*.txt`.
