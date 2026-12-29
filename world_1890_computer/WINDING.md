# Winding the computer: turns, wire, and the winding machines

Counts come from the mapper (`NATIVE_WIND=1 sdloop chain native <netlist> 12`, results in
`sim/native_winding_results.txt`). Sizes, times and machine designs are my estimates and are marked as such.

## 1. Turns per core (book turns used everywhere in the simulations)
Clock winding N0 = 29, output winding N1 = 31, input winding N2 = 6 per input, inhibit winding Ni = 8.

| core | windings | turns |
|---|---|---|
| inhibit or NOT | clock, output, input, inhibit | 74 |
| OR | clock, output, two inputs | 72 |
| delay or buffer | clock, output, input | 66 |
| constant ONE | clock, output | 60 |

## 2. Totals
| | cores | windings | turns |
|---|---|---|---|
| Hack-vN CPU, registered flags (2,950 cores) | 2,950 | 9,509 | **199,546** |
| ACC8 CPU, prefix adder (5,750 cores) | 5,750 | 18,394 | 387,866 |
| 256-byte RAM (RAM_LSM.md): 2,048 memory cores (4 passes each), 256 select cores (about 23 turns: drive 10, bias 5, output 8), 40 sense-chain cores | about 2,400 | about 1,000 + 8,200 plane passes | about 16,700 |

**Hack-vN plus RAM: about 216,000 turns.** In the CPU, 2,243 delay and buffer cores carry 74 percent of the
turns (148,000): the delay padding of NATIVE_CARRY.md is also most of the winding.
Clock windings alone are 43 percent (85,500 turns). They sit in strings of 20 to 40 cores (CLOCK.md) and can be
wound as one continuous wire per string.

**Update 2026-12-29 (closed-loop fix, netlist_sim/ANALOG.md):** one loop per inhibit winding adds 230 loops (3,557 to 3,787), about 1,150 diodes and 2,760 turns (about 1 percent of the turns); the CPU now has about 19,000 loop diodes at 5 per loop. The 45-unit clock raises the clock current to 0.51 A at 10 turns; the clock winding counts above (29 turns book, 10 turns demo) are unchanged. Joints: add about 2 per new loop (about 460).

## 3. Wire (estimates)
- Core: 16 mm mean path, tape 1/16 inch wide, 22 wraps of 1/4 mil tape (CORES.md); in a case, hole about 4 mm,
  height about 2.5 mm. One turn is about 8 mm of wire.
- Wire: d0.13 bare (about 36 AWG), silk or cotton covered to about d0.2: 0.0133 mm2, 1.3 ohm/m. A drive loop of
  0.11 A is 8 A/mm2, acceptable for a pulse. The busiest core has 74 turns of d0.2 through a 12.6 mm2 hole
  (about 3 mm2 of wire, 24 percent).
- Hack-vN CPU: 200,000 turns x 8 mm = 1.6 km, plus loop leads (about 3 x 25 mm per core) 0.2 km: **about 1.8 km,
  about 0.2 kg of copper.** ACC8: about 3.5 km. RAM: about 0.2 km (long sense and word wires).
- Winding resistance: the 31-turn output winding is 0.25 m, 0.3 ohm: small against the loop's 1 to 2.5 ohm
  but it was not a parameter varied in the simulations.
- Wire and its silk or cotton covering are a stock item (project rule), so no wire drawing or covering machine
  is counted.

## 4. What has to be done by hand or machine
- About 10,500 winding operations (CPU 9,500, RAM 1,000) and about 8,200 single wire passes in the RAM plane
  (a long wire threaded through hundreds of cores).
- About 15,000 wire-to-wire or wire-to-diode joints (2 to 3 loops' worth of ends per core; estimate). A loop
  wound as one continuous wire (sender winding, diode, receiver windings) saves joints but needs the receiver
  cores to be placed next to the sender while winding: a placement constraint, not studied.

## 5. Winding machines
Three different jobs, so not one machine. Motor windings (MOTOR.md in the project) are a fourth.

| Job | Machine | Basis |
|---|---|---|
| Core windings (1 to 74 turns on a 4 mm hole) | **ring-shuttle toroid winder** (below) | new |
| Clock strings (29 turns per core, 20 to 40 cores on one wire) | same winder with a core carrier that steps along the wire | variant |
| RAM plane: one wire through hundreds of cores | hand threading with a needle, or a needle-and-guide jig; per plane | new, small |
| Motor field coils (1,286 or 4,568 turns on a bobbin) | the lathe with a traverse on the lead screw | existing (MOTOR.md step 5) |
| Motor armature (500 or 1,541 conductors through slot mouths) | needle winder | not designed (MOTOR.md) |

**Ring-shuttle toroid winder (concept, not drawn).** The wire is stored on a thin split ring (two brass halves
and a hinge pin) that is opened, passed through the core hole and closed. The ring runs in three grooved
rollers (one driven) and turns about its own circle, once round the core per turn. Wire is paid off the ring
under a felt tension brake; the ring holds about 1 m of wire, about 110 turns of this core. Drive: the motor
module (24 V, 6000 rpm, MOTOR.md) with its pulse count, so the turn count is the motor's own
counter; a ratio of about 50:1 gives 2 turns per second to 10 turns per second. Parts, about 8 types: ring half
(2 variants), hinge pin, roller (turned, 3 per machine), roller frame, core holder with a reversing clamp
(for the winding direction), tension brake, wire spool. All turned, drilled or sawn: shop-makeable.
What it shares with the motor machines: the motor module with the pulse counter and the tension brake.
What it does not share: the shuttle ring, the roller frame and the core holder (per core size), unlike the
needle winder, which needs the armature arbor and a slot indexing head.

**Time (guess, not measured).** At 5 turns per second the turns of the Hack-vN CPU are 200,000 / 5 = 11 hours,
but loading a core, opening and closing the ring and finishing the ends take about 30 s per winding,
so about 10,500 x 40 s = **about 115 hours** for CPU and RAM. By hand perhaps three times that. Handling,
not turns, dominates, so a strings-of-cores carrier (the clock strings) and winding several cores of a
batch before opening the ring are what would actually save time. The machine's value is exact turn counts
(read from the motor pulse counter) and fewer faults, not speed.

## 5b. The ROM changes the picture
SYSTEM_SIZE.md: with an 8 KiB diode ROM the computer is about 31,000 cores and about 1.9 million turns (15 km of wire); the ROM
is about 80 percent of it (about 25,500 cores, mostly the buffer trees of the address decode). The 216,000 turns above are the CPU and RAM only.
At 40 s per winding that is about 84,000 windings and roughly 900 hours: a ROM redesign matters more than any CPU saving.

## 6. What this says about the replicator estimate
- The computer is not cheap in labour: a person-month of winding for one CPU and its RAM. Two or more copies
  (the project allows several computers) multiply it.
- The delay padding (74 percent of the CPU's turns) is the place to save: ring registers, retimed carries
  and fewer buffers (NATIVE_CARRY.md, CLOCK.md) are also the winding savings.
- The winder itself is about 8 part types and one motor module: small beside the lathe.

## 7. Open
- Core case and hole size are assumed; the real tape core size may change turn length and fill.
- Whether 6-turn input windings and 31-turn output windings can all be wound with one wire gauge.
- Joint count, joint method (twist and solder, or crimp) and the joint failure rate (G6, wiring).
- Time per winding operation: measure on a first prototype.
- RAM plane threading time (8,200 passes) and the jig for it.
