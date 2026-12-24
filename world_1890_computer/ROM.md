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

## R2 word-core simulation (4,096 words x 16 bits)

Simulator: `sim/src/rom.rs` (`sdloop chain rom ...`). One word core W drives K parallel branches. Each branch has a data diode and a receiver core. W is reset by a drive pulse, and every populated branch sets its receiver.

### Output side, germanium diodes
- K=16 design: W flux 3.41x a standard core, n1 = 9, n2 = 15, drive 6.24 At, branch resistance 3.27 ohm, loop inductance 10.6 uH.
- Passes 24/24 random builds at the book spreads and 24/24 at 1.5x the spreads. It passes 19/24 at 2x.
- Works for any number of populated branches from 1 to 16.
- Drive window: -30% to +10%. Any branch resistance from 1 to 8 ohm works.
- Peak current in W's winding is 0.67 A (limit 0.8 A), and each branch carries about 50 mA.
- K=8 also works (24/24 at x1, x1.5 and x2).

### Output side, copper oxide diodes
- Fails. At 1 cm2 the germanium design gives 0/24, and the best search result is 12/24. At 3 cm2 it gives 5/24, and at 0.2 cm2 it gives 0/24.
- Cause: W is left with 0.065-0.078 of its flux (limit 0.05), and the forward drop at about 50 mA per branch is too large.
- A hand-made Cu2O data diode therefore cannot support 16 branches per word core in this model.

### Input (select) side
The word core is itself an inhibit gate: AND(x, not y), with a 6-turn input and an 8-turn inhibit winding. Results with ordinary 1x driver cores:
- Select (x=1, not y=0) sets W only to 0.39 of its flux. The three other input combinations are correct (W stays 0).
- Driver cores with 2x the flux bring W to 0.89 nominally, but only 4/24 builds pass the 0.95 threshold.
- Fewer turns or lower loop resistance do not help.
- Conclusion: a ganged inhibit-core select does not work for a 3.4x core. The select needs a dedicated power driver, as in option R3, which adds about 192 drivers and the large selection diodes.

### Verdict
R2 output stage: viable with germanium, not with Cu2O. R2 select stage: not viable as simulated and needs power drivers. Not modelled: leakage of the other 4,095 reverse-biased diodes per bit line, and the byte-select stage.

### Follow-up: slower pulses, lower branch current, galena point contacts, leakage
Simulator additions: diodes `gal`, `galgood`, `galbad` (point contact: knee 0.15-0.25 V, series 40-100 ohm cm2, back resistance 1.5k / 4k / 40k ohm cm2), `ROM_IMAX` (cap on branch current) and `ROM_LEAK=N` (N other words' reverse diodes on each bit line, lumped into one loop per receiver). Script `sim/rom_scan.sh`, outputs in `sim/rom_out/`.

- **Slower pulses do not rescue Cu2O.** At 1 cm2 the left-over flux in W stays about 0.08 for 12, 40 and 120 us pulses (limit 0.05). The residual comes from the knee of the forward curve, not the speed.
- **Lower branch current (hill-climb search, 16 branches):**

| diode | 20 mA cap, builds passing x1 / x1.5 / x2 | 10 mA cap | 5 mA cap |
|---|---|---|---|
| germanium | not run (50 mA design: 24/24) | 0/24 | not run |
| Cu2O 1 cm2 | 9 / 0 / 0 | 0/24 | not run |
| galena-like | 18 / 5 / 0 | 0/24 | 0/24 |
| galena, poor back resistance | not run | 0/24 | not run |
| galena, good back resistance | not run | 0/24 | not run |

  At 10 mA even germanium fails, so that is a limit of the design space (turn counts up to 30 per winding, core flux), not of a diode. About 20 mA per branch is the floor found so far, and only galena-like diodes get near passing there.
- **Leakage of other words' diodes:** germanium is unaffected by 2,048 or 4,095 diodes per bit line (24/24). The galena-like and Cu2O designs fall to 0/24 at 512 diodes. A galena point contact with good back resistance (40k ohm cm2) passes 14/24 with 16 other diodes and 0/24 with 128. This is the decisive limit for any weak diode. A 4,096-word array of point contacts would need isolation (for example a diode per bit as well as per word, or a select switch), not just a better diode.

### Verdict after the follow-up
A single-diode-per-bit wide ROM (R2) is germanium-only. Cu2O and galena-like diodes fail on forward drop (Cu2O) and on leakage (both). R3 (select power driver per word, short bit lines) or R4 (2 KiB ROM, rest from tape) are the options that tolerate these diodes. Bit-line length, not frequency, is the knob: the allowed number of words per bit line is under about 16 for the good galena case.

### Clamped contacts, and sizing for weak diodes
A screw-clamped contact (as in the crystal detectors that replaced the cat's whisker) has far more area than a needle, so the area parameter of the model is the right knob. The `gal*` rows use 1 cm2 and are plausibility tests only. A measured clamped contact (area, forward curve, back resistance) is the missing input.

Leakage scan, 20 mA design, branches passing at x1 spread:

| other diodes on the bit line | 0 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|
| galena, good back resistance | 18/24 | 15/24 | 15/24 | 14/24 | 11/24 |
| Cu2O 1 cm2 | 9/24 | 0/24 | 0/24 | 0/24 | 0/24 |

Cu2O at its measured back resistance (11k ohm cm2) tolerates no neighbours at all in this circuit. Good galena degrades slowly, so a bit line of 16 words is the working limit, and none of these builds reach the 24/24 that germanium gets.

Rough sizing for an 8 KiB ROM with at most 16 words per bit line (estimate, not simulated):
- 8,192 words x 8 bits = 65,536 bit positions, so 4,096 receiver cores (one per 16 words per bit).
- OR tree to combine them: about 4,088 cores. Word select: one core per word (8,192) or 2-D decode with drivers.
- Total about 16,000-20,000 cores plus 65,536 / 2 data diodes, against 25,500 cores for R1.
- R4 (2 KiB ROM and a thin interpreter, rest streamed from tape) stays at about 6,650 cores and fits weak diodes best.
