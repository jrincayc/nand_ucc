# Open items: the world_1890_a computer (updated 2026-12-28)

(The arm/lathe list is the project doc OPEN_ITEMS.md; this one is only for the computer.)

## Decided / done (for orientation)
Parallel magnetic pulse-amplifier logic with germanium, copper-oxide or (for the demo) silicon 1N4148 diodes, two-phase clock (14 us phase),
2-input inhibit/OR cores, word-organised metal-core RAM (RAM_LSM.md), native-mapped CPU (NATIVE_MAP.md:
Hack-vN 4,555 cores, T = 38).

## Open: CPU logic
1. Carry and address-path structure: done for Hack-vN (NATIVE_CARRY.md: 3,932 cores, T = 32). ACC8 too (5,761 cores, T = 32). Registered flags (ISA change, jump target is A after the instruction) done for Hack-vN: 2,950 cores, T = 26; not for ACC8.
0. **ROM (SYSTEM_SIZE.md): an 8 KiB diode ROM is about 25,500 cores, 29,000 hand-placed diodes and 1.7 million turns, 80 percent of the computer.** Decide its organisation and size (R1 to R4); simulate a word core driving 8 or 16 diode branches; fix the 13-bit address map (8 KiB ROM + 256 B RAM + arm registers do not fit).
1b. Delay breakdown of the 2,950-core CPU (NATIVE_CARRY.md): end padding to T about 810, reconvergent
   balancing about 880, buffers 302. Stored-cell (ring) registers need no extra clock phase, only a tick strobe; net saving about 250 cores (CLOCK.md); not designed.
2. Fan-out buffers (273 for Hack-vN) not optimised; a core with a split output winding is not simulated.
3. Per-register hold circuits, bit-serial datapath, DC-bias ONE: listed in COUNT.md, none tried.
4. Mapper is a tree cost per cone; DAG sharing inside cones would lower the count a little.
5. Whole-CPU tolerance run: DONE as a first pass 2026-12-28 (ANALOG.md in netlist_sim/): resync passes at book spreads, closed loop FAILS (weak ONE out of inhibit/NOT);
   an ideal restoring stage fixes it. Timing (clock distribution, two-phase clock) is still not simulated.
6. The Hack-vN instruction set vs. the replication program: how many ticks per replication step.

## Open: memory
7. Creep of cores under repeated sub-threshold current: needs hardware (experiments/EXPERIMENT_CORE_CREEP.md, Joshua).
8. Power drivers for the RAM select matrix and the bias supply: estimated only (RAM_LSM.md).
9. Select cores' reversible-flux noise from the 255 other words; word-to-word coupling.
10. Search at 1.5x spreads for RAM designs with low disturb and a wider write window (the write window
    is narrow: only nominal write drive passed).
11. ROM as diodes on a wire grid (MCROM, ROM.md): the sense and drive side not simulated.
12. Power-off storage and its refresh/backup.

## Open: materials and parts
13. Copper-oxide rectifiers (the demo itself uses 1N4148 silicon diodes, 5 per loop; Cu2O is the 1890 target): measurements (experiments/EXPERIMENT_COPPER_OXIDE.md, Joshua, not yet done). The Cu2O sense
    chain fails at these signal sizes even with 0.4 V input; germanium works. Selection diodes in copper
    oxide need about 4.8 cm2 each (256 of them).
14. Core material: ultrathin 4-79 Mo-permalloy tape-wound cores assumed from the book; the 1890 route to
    the alloy and to tape that thin is not worked out, nor are ferrite substitutes for the plane.
15. Real spreads of cores and diodes vs. the book's spreads.
16. Material matrix (rung 0 and rung 1 over core x diode, material_matrix/MATERIAL_MATRIX.md): first pass DONE 2026-12-29 with assumed parameters (params/*.csv). Open: replace assumed F0, Sw, squareness and diode pulse ratings with measurements and re-run; Cu2O disc area and pulse rating; ferrite/iron-foil designs need the large-turn variants checked for winding leakage and stray capacitance.

## Open: system
15b. Winding: counted in WINDING.md (about 216,000 turns, 1.8 km of d0.13 wire, about 10,500 winding operations); the ring-shuttle winder is a concept only; joints (about 15,000 for CPU and RAM) are not in the shop design. Wire and covering are stock.
16. Fraction of cores that switch per tick (clock power), from a netlist simulation.
16b. Clock source (LC oscillator idea) and the clock distribution network are not counted.
17. External tape or card reader and writer, and the I/O (cost to be counted as machine need).
18. One computer per machine or one for the shop (SHOP_COMPUTER_NEEDS.md in the project).
18b. Counters and latches of SHOP_COMPUTER_NEEDS.md recounted natively; tape reader and writer design.
19. Count and information cost of the whole computer in bits for ESTIMATE.md.

- ROM R2 simulated (ROM.md): output OK with Ge, fails with Cu2O; inhibit-gate select fails, so power drivers are needed. Still open: leakage of 4,095 reverse diodes per bit line, byte-select stage, a Cu2O-compatible ROM (R3 or R4).

- netlist_sim layer 1 done (NETLIST_SIM in netlist_sim/README.md): explicit physical netlist, kernels K1-K4 pass. The CPU is 3,414 cores at T = 36 with real fan-out (cloning, replicated registers), ring-register strobes and a 6-level memory in the loop, not 2,950 at T = 26; each memory level costs about 100 cores and one level of T. Open: memory latency in levels from the real ROM/RAM, fan-out-aware mapping, layer 2 (parameters and failures), layer 3 (placement, memory planes).

- MEMORY_LATENCY.md: RAM 10 levels, ROM R2 14, R3 style 23; CPU 4,308 cores at T = 44 with R2. Open: simulate the decode and sense path end to end; consider a memory data register with wait ticks (ISA change) to take memory out of T.
- Memory data register with wait ticks: DONE in simulation 2026-12-29 (MEMORY_LATENCY.md, netlist_sim/run_mdr.sh): wait rule from state alone (st1, st2, st8, st16, st4 with ir[12]); all 5 kernels pass; CPU 2,947 cores at T = 26 versus 4,489 at T = 46 (R2); K4 +4 percent time. BUILT into the netlist 2026-12-29 (netlist_sim/add_mdr.py): 3,216 cores T = 26 with gated register strobes, 4,032 T = 28 with logic hold; all kernels pass. Strobe gate DONE 2026-12-29 (STROBE_GATE.md: 2 inhibit cores plus 12 delay cores, CPU 3,230 cores at T = 26, all kernels pass); tick one-shot DONE as a 26-core ring (STROBE_GATE.md, passes at the 45-unit clock, fails at 34); register cells and strobe trees now COUNTED (STROBE_GATE.md, last section): MDR CPU all-in 3,853 cores at T = 30 vs 4,914 at T = 50 in-tick (22 percent fewer cores, 10 percent slower); open: token resynchronisation, longer-run statistics of the ring, simulation of the cells inside the CPU netlist; analog check of the gate cores; a 16-bit MDR for instruction fetch; update WINDING.md turns and diode counts to the MDR CPU (SYSTEM_SIZE.md core counts done).

- ROM decision (R5 core rope, 8 KiB, 16 groups of 256 words; status 2026-12-29 in ROM.md: sneak paths, driver waveform, restore done; read budget 17 levels fits only with the MDR; the Cu2O disc pulse rating gates it): was: simulate the 64x64 word-select matrix with Cu2O plates at 0.3-0.7 A; interface S0 to logic; measure real wire R/L for the nu<=255 limit; wiring (threading) procedure and error rate.
- R5 select matrix: sneak-path model (floating lines), current-limited line driver, copper plate area (about 2,000-4,000 cm2 of Cu2O discs).
- Reliability: core tester and replacement scheme; Layer 2 injection from sdloop pass tables (tolerance failures, not just stuck-at); ROM/RAM array faults.
- Per-gate tail fit uses only 200 builds per point; run gatetail with GATETAIL_N=5000 on the sorted-cores spread (x0.5) to check the 1e-5 claim.
- x0.5 tail checked to 5,000 builds (0 failures); 1e-5 itself cannot be confirmed by simulation, only by testing real cores.
- Experiments: experiments/SAFETY.md written (lead, hot work, dust, surplus parts); experiments/figures/ has setup SVGs. Still to do: review experiments/SAFETY.md against the SDS of each material bought; add a waste-disposal note once the materials list is fixed.
- MEMORY_MAP.md proposed (14-bit address, 256 B RAM, ROM at 0x1000-0x2FFF as two 4 KiB banks). To do: widen netlist_sim machine to 14 bits and the Hack-vN flags netlist address output.
- Decide whether K2 (590 B RAM) and K3 (835 B RAM) must run on the 256 B machine or are the wrong yardsticks; if so rewrite them to stream buffers from tape.
- Decoder speed: huff.asm costs 420 instructions per symbol; the tuned decoder (K5fast) 135 (0.39-0.47 s per symbol, a 300 kbit plan tape about 10-12 h). A table-driven decoder may give another 1.5-2x (estimate only); check against the tape reader rate.
- Layer 3: rope word cores, sense cores and RAM plane cores are behavioural in `netlist_sim`; give them faults (stuck word core,
  open/short sense wire) and wire R/L and sneak paths from the 64x64 select matrix.
- Layer 3: select-and-read time of a rope core (taken as 2 levels) should come from `sdloop rope` with the line drivers.
- RAM select matrix done in MATRIX.md (10 turns, 0.73 A, 4.8 cm2 discs). RAM select transient done in MATRIX.md: the disc capacitance sends displacement current through every unselected winding, so the 32 RAM line drivers must be slow resistive push-pull stages (about 5 ohm, 12.3 V and 8.5 V rails, about 10 us edges); thin margin (51 % of the set threshold at book spreads, 91 % at x1.5), set by the disc capacitance, which must be measured. RAM_LSM rerun with the real waveform FAILS (0/12 builds, MATRIX.md): anticoincidence select analysed in RAM_LSM.md and with the full 16x16 line model (works: 12/12 builds; needs the 32 driver edges matched to 0.5 us, column current within 20 % of the row current, battery 12 V or more, selected column open; driver start-time spread derived: about 0.4 to 0.5 us worst case with all 32 drivers on one clock string, see RAM_LSM.md). ROM transient run once (nominal): OK with 2 to 4 ohm drivers. Done 2026-12-27 (MATRIX.md): ROM select spread runs (worst spurious 41 to 48 % of threshold), rope read and restore cycle with the real waveform (24/24 with a 1.0 At set pulse for 16 sense wires; 0.6 At fails). Still open: the 4 V back-emf model, push-pull drivers on all 192 lines, leakage current 1-2 A from the unselected drivers, line R/L, per-row set winding for the ROM (simulated in ROM.md, not yet in the netlist or the cost counts: 64 drivers, about 130 delay cores, one more wire per core), measured reverse resistance of the discs.
- `stats.total` overstates physical cores by 2.5 % (CPU) to 20 % (memsel); fix the estimate or report list sizes everywhere.
- Anticoincidence RAM select is in `gen_memsel.py` and `netlist_sim` (MEMORY_MAP.md, 2026-12-27): memsel 1,352 cores, K1 and K5fast pass. Line drivers are now counted by hand (576 cores, MEMORY_MAP.md, whole computer about 13,700 cores, CPU at mem=18: 4,739 cores, T = 50; the mapper folds buffers so they cannot sit in the netlist); `figures/ram_word_detail.svg` and `computer_overview.svg` updated, but `rom_rope_detail.svg` and the overview's ROM box still describe the 128 push-pull line drivers only.

## Added 2026-12-28 (this session)
- **CPU closed loop (netlist_sim/ANALOG.md): FIXED 2026-12-28 without extra cores** (one loop per inhibit winding, 5 diodes, clock 45 units; closed loop passes on 4 of 4 random builds at book spreads, fails at 1.5x). Old text, kept for history: an inhibit/NOT core with a = ONE, b = ZERO outputs only 0.56-0.83 of full flux; the next stage that reads it as an inhibit input fails
  (seeds 1, 2, K1 ticks 0-29: 15 and 19 ticks with a wrong register capture). Ideal restoring stage after each inhibit/NOT passes (0 wrong, 8 ticks). (The restoring cores are not needed: `NS_RESTORE` in the mapper would cost 4,282-5,016 cores at T = 42-54.) DONE 2026-12-29 (WINDING.md, SYSTEM_SIZE.md, CLOCK.md, experiments/bom.csv): update the winding counts (+230 loops, +1,150 diodes, +2,760 turns), the demo wiring and the clock driver (0.51 A at 10 turns instead of 0.34 A), rerun with K3 and more ticks, and at 1.5x with selected cores (x0.5-x1 spreads); check the 1N4148's 450 mA repetitive peak against the 0.45-0.5 A loop peak.
- Current CPU size in netlist_sim: 3,610 cores at T = 38 (14-bit address, mem = 6), not the 3,414 at T = 36 above; with memory latency budgets 4,105-4,906 cores at T = 42-54.
- Single-rung limits (CORES.md update): threshold up to about 3x book, Gs up to 2-3x; spread headroom of the CPU is only about 1.0-1.3x book (TOLERANCES.md).
- Core materials (CORES.md): melt-spun Co-based ribbon ranked best; no experiment document written; melt-spinning hazards need their own safety text if it is.
- Information count (INFO_COUNT.md): one computer 0.14-0.16 Mbit LZMA2, 0.25-0.26 Mbit Huffman; item 19 is done. Open: the ROM image does not exist yet (estimated 22,000-43,000 bits), a structured tape coding of the netlist might halve its Huffman cost (not built). Always report both coders.
- Housekeeping: `experiments/bom.csv` synced to BOM.md 2026-12-29; `figures/rom_rope_detail.svg` still to redraw; measure the Cu2O disc capacitance and reverse resistance;
  clock distribution network and the real tape reader/writer are not designed; set `rung2.rs` defaults to the recommended demo values.

- Baseline decision 2026-12-29: keep the faster in-tick CPU; MDR (MEMORY_LATENCY.md, STROBE_GATE.md) is an optional core-saving technique only, because the shop needs about 180 instr/s. Open: measure exact ticks per instruction and instr/s from the kernels; revisit the R5 ROM read budget for the in-tick CPU; check the instruction rate against SHOP_COMPUTER_NEEDS.md.

- R5 ROM for the in-tick CPU: DONE as a budget 2026-12-29 (ROM.md, last section): T 50 and 4,914 cores against T 48 and 4,726 for R2, about 238 instr/s, R5 stands; each extra level of the 17-level read budget costs 1 level of T (2 percent). Still open: end-to-end simulation of the read path, Cu2O disc rating.

- Instruction rate measured 2026-12-29 (MEMORY_LATENCY.md, last section): in-tick R5 CPU 249 to 274 instr/s on K1 to K5fast (2.6 to 2.9 ticks per instruction); open: the shop control program's own mix.

- Shop loop measured 2026-12-29 (SHOP_LOOP.md): interpreter 73 instr per command (one unit) or 170 (nine units with a switch per command); option A needs 153 instr/s of the in-tick CPU's 259, and 516 if the tape is Huffman coded (does not fit); option B needs 7 to 48 each. Open: the 180 instr/s in SHOP_COMPUTER_NEEDS.md applies to A only; add homing, probing, error handling and the real tape token format to the mock; a cheaper context switch.

- Direction 2026-12-29: several computers (option B). Open: re-size the per-unit computer on the MDR CPU (SHOP_LOOP.md, last section): ROM per unit, RAM per unit (256 B plane), counters, tape reader per unit or shared.

- Priority 2026-12-29 (Joshua): finish Hack-vN first, with full CAD (CPU from the netlist, memory, I/O, clock and rectifier boards, rack, tape machine), and the tape reader and punch before other items. Tape machine first design DONE (TAPE_MACHINE.md, cad/tape): 125 cores of ports, protocol test passes, 80 instr and 294 ms per row copied. Open: contact-to-core DC input (rung 1 run), output drive stage, real paper tests, lever and ratchet CAD, Rust netlist_sim port model, then CPU CAD generated from the netlist (pockets, per-core winding table, wire list).

- Tape port electrics 2026-12-29 (TAPE_MACHINE.md, sim/contact_results.txt): contact-driven input simulated (4 turns, 4 V, 20 ohm, series diode: works from 0.33 At up; 8 turns fails by volt-seconds); core-to-relay output simulated (12 turns, 28 to 35 mA into 40 ohm 0.1 H with a freewheel diode); port count now about 80 cores. Open: strike and feed solenoids need a power relay stage (1 A), Cu2O diodes in the contact loop, real contacts.

- CPU CAD 2026-12-29 (CPU_CAD.md, cad/cpu/): explicit build list for the in-tick CPU: 4,873 cores at T = 50 (ring needs 50 stages, register copies are real cores, 24 dead capture cores pruned), 5,114 loops, 25,570 diodes, 122,394 turns (demo) or 336,089 (book), 30 plates, 449 mm stack, wire list and winding table, tables verified against the netlist. Open: loop lengths (median 205 mm, longest 1,241 mm) need a better placer or a long-loop analog run; analog check of cells, reader trees, 50-stage ring; WINDING.md rewrite; the memory-side CAD (RAM, ROM rope, select matrix, line drivers, clock and rectifier boards, rack, tape levers); the 4,914 count in STROBE_GATE.md and SYSTEM_SIZE.md is superseded by 4,873.

- Memory-side CAD 2026-12-29 (MEMORY_CAD.md): memsel 1,130 and memout 600 cores built explicitly, ROM rope (4,096 + 256 S0, 16 + 1 plates, 4,096 discs, threading list), RAM (2,344 cores, 10 plates), driver and clock boards (placeholders), assembly 855 x 1,310 mm, `cad/plate_out.py` one-plate output. Whole machine about 13,380 cores. Open: clock strings of 94 to 149 cores (CLOCK.md assumed 20 to 40), long loops in memsel and memout, power stage designs, final ROM image for the threading list, re-verify the NS_MEMCORES run.

- Placer and clock strings 2026-12-30 (CPU_CAD.md): annealing placer (CPU loops median 121 mm, longest 1,045 mm), clock strings split to NMAX (book 71 cores, 87 strings; demo 14 cores, 372 strings). Energy-recovering clock drive done as a string model (CLOCK.md, sinedrv): about 102 W instead of 301 W for the CPU. OPEN: whole-CPU analog run with the sine waveform and per-string spread, bus regulation to 10 percent, alternator; long loops across plate groups (bank plates and level-group boundaries could be placed adjacent); (memsel/memout round-trip verifier done).

- Tape machine 2026-12-30 (TAPE_MACHINE.md, cad/tape/mechanics.py): punch hammer energy, levers, ratchet and pawl, tape-out finger and reel sizes done as estimates plus CAD interference checks. OPEN: real paper/punch/contact tests, reverse pawl, bin and brake. (Rust netlist_sim port model done; port cores not in the physical netlist.)

- Sine clock in the whole-CPU analog run 2026-12-30 (CLOCK.md): slow corner clean at 54 to 72 V, 48 V fails; fast/random builds as bad as the ideal pulse. OPEN (bigger): the book-core loop needs a rectifier dropping about 0.24 V at 0.15 A and a loop R/L 14 times lower than the demo's; with the demo's 5 silicon diodes the book core fails completely. Check against the material matrix / Cu2O experiment. Also: fast-corner tuning of the scaled loop, per-string choke trim.

- Core and diode paths 2026-12-30 (CORE_PATHS.md): the CPU CAD 'book' profile (0.32 uWb) is outside the material matrix; matrix-supported designs need 1 to 24 kW of clock power and strings of 3 to 15 cores. DECIDED 2026-12-29: matrix-supported profiles added to gen_cpu.py (PROFILE=orthonol|ferrite), see CORE_PATHS.md; next: analog run of the Orthonol profile, sine drive re-size, cooling of about 4 kW.

- Orthonol profile analog run 2026-12-30 (CORE_PATHS.md, netlist_sim/run_orthonol.sh): matrix clock 4.37 At FAILS in the whole-CPU model; passes at 6.3 At but loop peak 0.44-0.56 A exceeds the 0.4 A rating of a 2 cm2 disc. OPEN: larger disc (3-4 cm2) or retune core; sine drive for 16-turn, 9-core strings; gen_cpu.py orthonol clock At/turns (still 4.368 At, 11 turns) to be updated; cooling of about 4 kW.

- Orthonol profile updated 2026-12-30 (CORE_PATHS.md): 4 cm2 disc, 6.3 At, passes four corners inside the assumed rating; gen_cpu.py PROFILE=orthonol regenerated (635 CPU strings, about 6.6 kW rail power with resistors, about 2.8 m2 of oxide for logic loops). OPEN: sine drive for 8-core 16-turn strings; whether 2.8 m2 of Cu2O discs is makeable (disc yield, pulse rating, Cu2O experiment); more ticks and 1.5x spreads in the analog run; cooling.

- Disc capacitance sensitivity 2026-12-31 (CORE_PATHS.md): at 0.2 uF/cm2 the Orthonol 4 cm2 design fails (13 wrong reads slow corner); measure Cu2O capacitance per cm2; search a design point for the high-capacitance case. COMPUTE_EFFORT.md started (rule: log any run over 1 minute or 1 GiB); Joshua to add wall time and memory for the dzvp 3x3x3 Cu2O run.

- Radio-Craft 1933 (BANDS.md): Cu2O rectifier resistance halves between -20 and +60 C and disc capacitance limits frequency; add temperature dependence of the diode (and of core thresholds) to the cooling item; run the analog case at +/- 30 C with a resistance scaling; still no capacitance or barrier thickness measurement.

- Westector WX6 data (BANDS.md): R_rev x C of one cell about 220 us matches the model's 220 us; forward/reverse ratio 3,000-5,000 against the model's 10,000; knee 0.17-0.33 V per cell against 0.43 V; heat degrades the oxide. Still no barrier thickness or area: measure C and R_rev per cm2 on real discs (Cu2O experiment). If the barrier is 10x thinner than assumed, both C and leakage get 10x worse (0.2 uF/cm2, 1,100 ohm.cm2): run the analog case with both.

- Orthonol 4 cm2 at 0.2 uF/cm2 with reverse 1,100 ohm.cm2 (thin-barrier case, per Westector product): analog runs did not finish in 2 h 18 min here, no result. Needs a faster solver step or a single-tick/partial-CPU run (NS_ACUREV env added to analog.rs; run with NS_ACUREV=1100).

- Phase length vs disc capacitance (Orthonol, 4 cm2 disc, 0.2 uF/cm2, reverse 11,000 ohm.cm2, slow pattern, one tick, dt 0.2 us; netlist_sim/run_phase.sh, runs/ph_*.txt): phase 28 us 11 wrong inhibit reads (weakest 0.44); phase 56 us 0 wrong (inhibit 0.53, OR 0.74); phase 112 us 0 wrong, identical margins. So 56 us (about 130 instr/s) removes the capacitance failure at this leakage. Not run: 224 us (stopped; expected identical), the 1,100 ohm.cm2 reverse case at 56 us (the 28 us version did not finish in 2 h 18 min). The register-capture flag (one register copy wrong at tick 100) appears at every phase and was already present in earlier 0.02 uF/cm2 runs (orthc_a4_slow); I had not reported it; it needs its own look.
