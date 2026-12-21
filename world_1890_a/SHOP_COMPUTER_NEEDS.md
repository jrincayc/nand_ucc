# What the shop computer or computers must hold (2026-12-20, README step 115)

For the computer design conversation. **Everything here is an estimate from the lathe, arm and car design; the other machines are not designed, and no computer is simulated.** Inputs: `INTERFACE.md`, `LATHE_ELECTRICAL.md` section 4, `MACHINES.md`, the plans, and the computer docs `COMPUTER_COUNT.md` (Hack-vN 10,761 cores, about 100 to 200 instructions per second at 17.9 kHz), `COMPUTER_ROM.md` (diode ROM), `COMPUTER_MEMORY_PLANE.md`, `COMPUTER_MATERIALS_1890.md` (tape 10^6 bits is about 320 m).

## 1. What the controller must do (from the design)

- **Execute plans.** A plan is a list of ops (STOCK, SET, HOLD, LOCATE, TOOL, TURN, FACE, BORE, BOX, CHAM, THREADCUT and so on). Across the 292 plans: 5,679 ops, 19,830 numbers, 19 ops per plan on average (largest 97). The commonest are BORE (947), BOX (693), TOOL, SET, HOLD, LOCATE (about 660 each).
- **Drive axis modules.** Every axis is one module (INTERFACE.md): armature direction, clutch current, pulse count in. Step per pulse 0.0023 mm (screws), 0.012 degree (turntable), 0.11 mm (car). **Pulses arrive at up to 600 per second per module. A computer doing 100 to 200 instructions per second cannot count them**, so each module needs a hardware counter with a preset (count down to zero, then stop the motor). The computer loads a count and starts the move; the counter stops it.
- **Procedures by touch** (INTERFACE.md section 3): homing each axis to its contact, probing, seating a part in the chuck, grip count, tool change, bolt-head search, thread pickup. Each is a loop of: command, wait for pulses stop or contact, read.
- **Sequencing the arm and cars** between machines, one part at a time (the arm is the serialiser).

## 2. Interface size (est.)

| Controlled unit | Outputs | Contact inputs | Pulse counters | Basis |
|---|---|---|---|---|
| Lathe | 33 | 11 | 7 | LATHE_ELECTRICAL.md 5f: about 33 outputs, 11 inputs; 7 fixed modules |
| Arm and car (8 modules, 8 home contacts, 4 seated) | 28 | 12 | 8 | ARM.md 26.5, INTERFACE.md |
| 7 other units (shaper, drill press, mill, grinder, furnace, scraping, power) | 17 each = 119 | 10 each = 70 | 4 each = 28 | **guess: half a lathe each** |
| **Total** | **about 180** | **about 95** | **about 43** | |

Outputs go to stock relays (a relay is a switch; the computer is the part that must be robust). Each output needs a held latch bit. Counter cost, est.: a register bit is 13 cores (COMPUTER_ROM.md), a 20-bit counter (1 m at 0.0023 mm is 430,000 pulses, 19 bits) is about 260 cores for the register plus its counting logic, **about 300 to 400 cores each: 43 counters are about 13,000 to 17,000 cores, as much as one CPU**. This cost is the same in both options below.

## 3. Memory and tape (est.)

**RAM per controlled unit:** about 64 bytes. Axis positions and counts (3 bytes each for up to 8 axes), tool and gear state, current op and its parameters (about 10 bytes), a few flags and a small stack.
**ROM** (interpreter and primitives, 16-bit words, est.): common core about 1,900 words (plan op dispatch 500, axis move and stall routines 400, homing, probing and touch search 500, error handling 300, tape reading 200). Unit-specific: lathe about 800 (turret index, gear shifts, chuck detent, grip count, thread pickup), arm and car about 900 (pick, place, tool latch, spreader, nut driver), the other 7 units about 400 each (**guess**), 2,800 in all. **All together about 6,400 words, about 102 kbit raw (12.8 KB).**
**Tape** (the plans compiled, 5 bits per op, 12 per number): 266,000 bits for the 292 plans at this design. Add arm and car handling, est. 1,000 bits per part type. For 242 part types: about 0.5 Mbit, about 160 m. For the fable's 600 types: about 1.25 Mbit, about 400 m (est.). For 2,400: about 5 Mbit, 1.6 km. The tape is read in order; RAM needs only one block, not the whole tape.

## 4. The two numbers

| | **A: one computer for everything** | **B: nine small computers** (one per unit, lathe, arm and car, 7 others) |
|---|---|---|
| Logic (Hack-vN class, 10,761 cores) | 10,800 cores | 97,000 cores (9 x) |
| RAM | 1 KiB (9 x 64 B plus tape buffer and stack) = 8,200 cores | 9 x 256 B = 18,400 cores (256 B is the easy plane size: 16 x 16 per bit, COMPUTER_ROM.md) |
| ROM (diodes about half the bits; cores about 3 per word, scaled up from the 256-word case in COMPUTER_ROM.md, an upper bound because decode scales less than linearly) | 6,400 words: about 51,000 diodes and 19,000 cores | every unit carries the common core: lathe 2,700 words, arm 2,800, others 2,300 each: 21,600 words, about 173,000 diodes and 65,000 cores |
| Counters, output latches | 43 counters, 180 output latches: about 18,000 to 20,000 cores | the same, spread out |
| Tape readers | 1 reader, but one tape sequenced across all machines, or one reader per machine tape and a multiplexer | 9 readers |
| **Total** | **about 57,000 cores and 51,000 diodes** | **about 200,000 cores and 173,000 diodes** |
| Heritable information | ROM 102 kbit; one netlist | **the same**: the common core once (30 kbit) plus the unit parts (72 kbit) = 102 kbit; the same netlist, built nine times; B only repeats the common core in the ROMs |
| Instruction rate for the shop | 100 to 200 per second for everything | 100 to 200 per second each |
| Wiring | shop-wide runs to every machine (tens of metres, noise on contacts and counter lines) | short runs; only a command line between computers |
| Failure | everything stops; a spare is a whole second computer (100 % extra) | one unit stops; a spare is one more of nine (11 % extra); all units are the same part |

**What this says:**
1. **For heritable information the choice barely matters.** The ROM, the netlist and the tape are the same either way; B builds the one design nine times. The 3.5 x in cores and diodes is build effort, not description.
2. **For build effort and robustness it matters a lot.** B costs about 3.5 times the cores and diodes (the common ROM core is repeated nine times, and it is the diodes that are hand made). A is cheaper in parts but loads everything on one machine that must never fail. Since the other conversation is finding it hard to build a robust computer, A concentrates that risk; B spreads it and gives spares at 11 %.
3. **A saturates.** Each unit issues a command about every 10 s (a move of 20 mm at 2 mm/s) and each command costs about 200 instructions, so nine units need about 180 instructions per second: the whole of Hack-vN at 17.9 kHz. A needs a clock 2 to 4 times faster (35.7 kHz gives about 400 per second), or fewer units active at once, or a smarter counter that does more per command. This is est. from 200 instructions per command, which I have not measured.
4. **Counters are the largest shared cost** (13,000 to 17,000 cores). A cheaper counter (a mechanical or a stepping-switch counter, or a counter built on the ring memory) would reduce both options by a third.

## 5. What would change these numbers

- Real designs of the 7 other units (the guess of half a lathe each is the weakest input).
- A real CPU size for a cell: the 10,761 cores are for Hack-vN with a 4 KiB ROM and an instruction set not tuned for this job. A cell computer that only runs a plan interpreter may be a third of that; this would favour B. Likewise ROM: a cell does not need the 1,900-word common core in full.
- Whether the plan interpreter is a computer program (ROM) or hard-wired (a stepping switch reads the tape and drives the counters directly), as the lathe's shaped-turning conductor bars already do for some cuts.
- The measured instructions per command.
- The handling cost per part type (1,000 bits is a guess).

## 6. Questions for the computer conversation

1. Which CPU is the base, and can it run at 35 kHz or more? (Needed for A.)
2. Is a 6,400-word diode ROM (12.8 KB, about 51,000 diodes) buildable, or is a smaller ROM with overlays loaded from tape required?
3. A cheaper counter than 13 cores a bit?
4. A shared tape reader with a multiplexer, or a reader per unit?
