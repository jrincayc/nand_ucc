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
- COUNT.md : first core count for a whole CPU (10,761 cores for Hack-vN from NAND; superseded, see NATIVE_MAP.md and netlist_sim/).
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

- DEMO.md, experiments/ : the small demonstration rungs 0-4, the as-built simulations of rungs 1 and 2 (silicon 1N4148 diodes, Metglas-class cores), BOM and safety text.
- netlist_sim/ : explicit physical netlist of the CPU (3,610 cores, T = 38) run on kernels K1-K5 (README.md there), and the analog whole-CPU tolerance run (ANALOG.md).
- INFO_COUNT.md : information content of the computer in bits (LZMA2 and Huffman, both always reported).
- DESIGN_ISSUES_REPORT.md : what kinds of problems the designs have, how they were found and fixed, what is open.

Status (2026-12-28): gates, adder, memory, register, clock, the CPU netlist (digital, kernels pass) and a germanium sense chain are simulated.
The demo rungs 1 and 2 are simulated as built. The whole CPU as an analog circuit passes the closed loop at book spreads (4 of 4 random builds, 8 ticks of K1) once every inhibit winding has its own diode loop and the clock is 45 units;
it fails at 1.5x spreads, so selected cores are still needed (ANALOG.md). The first closed-loop runs failed because two inhibit windings shared one loop (cause shown, fix costs 230 loops, no cores). Copper-oxide sense chain, the ROM decision,
real restoring cores in the mapper and every hardware measurement are open. Nothing has been built.

## Code
Compiled code in this project is Rust, dependency-free where possible, unless
there is a compelling reason otherwise.

* `netlist_sim/` -- digital netlist run and analog layer (`cargo build --release`; see netlist_sim/README.md and ANALOG.md).
* `sim/` -- the `sdloop` simulator (`cargo build --release`, then `sdloop chain <name>`;
  the names are listed in `sim/src/main.rs`). Result files are `sim/*_results.txt`
  and `sim/sense_*.txt`.
