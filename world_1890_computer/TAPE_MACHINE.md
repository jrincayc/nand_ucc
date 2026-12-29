# Tape reader and punch (first design, 2026-12-29)

Decided with Joshua 2026-12-29: paper tape, 8 data holes plus a feed hole, 10 rows per inch. This is the machine that holds the shop plans and that the replicator must also build (a part type: MATERIALS_1890.md). **Mechanical and electrical concept with a CAD model and a protocol test; the contact-to-core input, the output drive stage and the paper's real behaviour are not simulated or tested.**

## Tape
25.4 mm wide, 0.10 mm paper (CHOICE), rows every 2.54 mm. Eight data tracks at 2.54 mm across (y = -8.89 to +8.89 mm), data holes 1.83 mm, one feed hole 1.17 mm on the centre line **half a row ahead** of the data holes (so it never overlaps a data hole; the usual tapes put it between two tracks at the same row and the edges nearly touch). Web between data holes 0.71 mm. 1 Mbit is 125,000 rows, about 320 m (MATERIALS_1890.md).

## Reader (`cad/tape/tape_machine.py`, figures/tape_machine.svg)
* Nine brass leaf-spring fingers (1.0 x 0.15 x 22 mm, 0.5 mm tip) rest on the tape over a common brass bar. A hole under a finger lets it touch the bar and close a circuit; paper keeps the other fingers off. CAD check: the fingers reach the bar exactly through the holes of a test row (bits 10110010 read back) and press into the paper on an unpunched row.
* The tape is stepped by a 10-pin feed drum (8.09 mm) driven by a ratchet and pawl on a solenoid (one row per pulse, 40 ms); a second pawl gives reverse (read-after-write). The feed finger tells that a row is aligned; the CPU waits 5 ms for bounce (about 4 ticks).
* Electrical: each contact carries 0.1 A from a 4 V accumulator through 20 ohm into 8 turns on a port register cell (0.8 At, above the 0.3 to 0.5 At switching threshold of the demo core, with margin). The port cells are loaded every tick, so the cell output is the contact state of the last tick. Lead-acid cells: sulfuric acid and hydrogen on charging, so a ventilated place and no sparks near them.
* Reading speed is not a constraint: the CPU decodes at 134 instructions per symbol (K5fast), so about 1.7 symbols per second at 230 instr/s; the reader can wait between rows indefinitely.

## Punch
Nine steel pins (8 data, 1 feed hole) in a guide plate over a die plate (clearance 0.05 mm on the radius), each driven by its own solenoid through a lever. Shear force per 1.83 mm hole in 0.1 mm paper is about 17 N (perimeter 5.75 mm x 0.1 mm x about 30 MPa, my estimate; real paper must be tested), so a 20 N solenoid at 0.8 mm stroke (about 16 mJ) is enough; 24 V, 1 A for 30 ms. Eight pins fit at the 2.54 mm pitch only through staggered levers and two rows of coils (the CAD shows the coil bodies, not the levers). A chad bin is needed (about 0.26 mm3 per hole).

## Ports (memory map change)
The map in MEMORY_MAP.md gives reads of 0x0FE0 to 0x0FEF as unmapped and has no input at all. Proposal: a 16-byte port window 0x0FE0 to 0x0FEF (decode a13..a4 = 0x0FE, about 6 cores), carved from the old unmapped range.

| address | read | write |
|---|---|---|
| 0x0FE0 | reader data (8 contacts) | punch data latch |
| 0x0FE1 | status: bit0 reader ready, bit1 punch ready, bit2 reader tape out | control: bit0 strike, bit1 punch feed, bit2 reader feed (0 to 1 edge starts the action) |
Ready drops 2 ticks after a command (pawl or armature leaves home) and returns when the contact reports home. Cores: 12 input cells (8 data, feed-aligned, punch-home, tape-out; 4 cores each with its leaf) = 48, 11 output latch cells = 44, output drive stages for 11 relays about 2 cores each = 22 (**open**: a saturable-reactor stage from a 24 V supply is the usual design; relay coils at 200 ohm need about 10 V at 50 mA, more than a core's own output), decode 6, read OR 6: **about 125 cores per reader and punch pair** (SYSTEM_SIZE.md had 100). One computer needs a pair, or only a reader if the punch is shared; the replicator copies tape, so at least one punch exists in the shop.

## Protocol test (`workloads/tapecopy`, `isa_additions/tape_device.py`, `export_tape.py`)
A 136-byte Hack-vN program copies the tape from the reader to the punch row by row: wait for ready, read the row, wait for the punch, write the data latch, strike, wait for the armature to leave and return, feed both tapes. Run on the gate netlist (not the Rust netlist_sim) with a timed device model (feed 40+5 ms, strike 30 ms, 1.4 ms per tick = the in-tick CPU at T = 50): 100 random rows were punched identically, **no protocol error**. Cost: **80 instructions and 210 ticks per row, 294 ms per row** (CPU bound: the mechanics need about 57 ticks, so waiting is not the limit; overlapping the next read with the punch would help). Copying 1 Mbit (125,000 rows) is about 10 hours; the 266 kbit of shop plans about 2.7 hours.

## Not done
* Contact current as a DC set drive of the register cell (the demo's inputs are pulses); needs a rung 1 run with a DC input winding and 2 ms of bounce.
* Output drive stage (core to relay) and the relay for the strike and feeds.
* Real paper: tear strength at the 0.71 mm web, humidity, hole accuracy of a hand-made punch, wear of the fingers (brass on brass, 0.1 A).
* Levers of the punch, ratchet and pawl, reverse feed, tape spools and tension, end-of-tape switch; CAD has fingers, bar, drum, guide, die, pins and coil bodies only.
* The Rust netlist_sim has no port model, so the port read path is not in its core count or timing.
* Error handling (a missed hole, a double punch): none; the read-back by reverse feed and compare is the intended check.
