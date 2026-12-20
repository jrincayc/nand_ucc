# Diode-matrix ROM (MCROM) — first estimate

Idea (Joshua): a mechanically changeable ROM. A grid of wires, one diode at each
crossing that stores a 1, no diode where it stores a 0. Changing the program
means moving diodes (or swapping a card that carries them).

This is an estimate from the existing numbers, not a simulation.
The solver in `sim/` can model it (one loop per populated crossing), but no
run has been done yet.

## How a read works

Word line w is the loop from a word-select core's output winding. A populated
crossing (w, b) connects that loop through a diode into the winding of bit
receiver core b; the loop closes through a common return. A ZERO bit has no
branch, so the receiver gets no current at all.

* **No sneak paths.** An unselected word line sits at the return potential
  through its own (idle) word core. The bit line is positive while a read is
  in progress, so every unselected diode on it is reverse-biased.
* **No noise into ZERO receivers.** The gate fan-out limit (at most 2 receivers
  per loop) comes from noise reaching receivers that must stay ZERO. Here a
  ZERO receiver is not connected, so that limit does not apply to the bit side.
* **Reverse leakage.** With copper oxide (rrev = 11 kohm / area, `cuox.rs`) and a
  0.2 cm2 disc, 255 off diodes on one bit line are about 215 ohm in parallel.
  At 0.2 V on the receiver winding that is about 1 mA, against 26 to 50 mA the
  receiver needs: roughly 2 to 4 %. Germanium leaks much less.
* **Load on the word core.** One word core feeds up to 8 branches in parallel,
  each carrying a full receiver current. The core must supply about 8 times
  the energy of a single gate. That needs a larger word core or more output
  turns; it is the part of this design most in need of simulation.

## Rough cost, 256 words of 8 bits

| item | count | note |
|---|---|---|
| diodes | at most 2048, about 1000 populated | one per 1; no diode for a 0 |
| word-select cores | 256 | one per word |
| address decode | about 500 | 16 + 16 predecoded lines, each fanning out to 16 word cores through a buffer tree (fan-out 2 per loop) |
| bit receiver cores | 8 | with 4 or more input turns each, since one diode drops 0.2 to 0.4 V |
| total cores | about 800 | plus 1000 diodes |

For comparison: the register bit of REGISTER.md is 13 cores per bit, so 256 bytes
of that is about 26,600 cores. A 256 x 8 diode ROM is about 30 times cheaper per
stored bit, and its contents change by moving diodes.

If the word line is a single wire through all 16 AND cores of a line in series
instead of a buffer tree, the decode drops further, but the line driver then
needs 16 times the voltage. Not worked out.

## Things that need checking

1. The word core driving 8 parallel diode branches (above).
2. A 2-input AND made by one core with two input windings, each below
   threshold alone (a threshold gate), instead of three inhibit cores per AND.
   The margin between one and two inputs at F0 spread 4.8 % has not been tested.
3. Each Cu2O disc is hand made. About 1000 of them is a lot of oxidising and
   selecting; the experiment in EXPERIMENT_COPPER_OXIDE.md is for one disc.
4. The ROM alone does not solve the data RAM; see SENSE.md and MEMORY_PLANE.md.
   For 256 bytes a core plane is only 16 x 16 per bit (8 planes), where the book
   numbers give ONE about 97 mV and ZERO about 0, so half-select noise is no longer the problem.
