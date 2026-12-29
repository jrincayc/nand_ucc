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
   selecting; the experiment in experiments/EXPERIMENT_COPPER_OXIDE.md is for one disc.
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

## R5: core-rope ROM (threaded cores, no data diodes) and the ROM decision

Meyerhoff-style rope: each word is one rope core R; a stored 1 is a sense wire threaded THROUGH R, a 0 is a wire passing by. The
bit is the whole loop wire, so there is no data diode, no per-bit receiver and no diode material question. Cost of a bit is one
needle pass; the "mechanically changeable ROM" is a re-threading job. Simulator: `sdloop chain rope ...` (`sim/src/rope.rs`;
scan output `sim/rope_scan.txt`). Model: R is reset by a clock pulse, every threaded wire is a loop (1 turn on R, 4 turns on a
small first sense core S0 of flux 0.029 of a logic core, wire resistance 0.7 ohm per 255 unselected cores, 1 uH per 255), and
every wire also passes through nu unselected rope cores (lumped, multiplicity nu, ZERO or ONE start). Pass: all S0 reach 0.95,
R ends below 0.05, no unselected core moves more than 0.05. Book spreads x1 and x1.5, 24 builds each.

Results (first cut; drive search is a 1.1x grid up to 40 At, which was hit in the failing rows):

| ones per word (k) | R flux (x logic core) | builds x1 / x1.5 | note |
|---|---|---|---|
| 1, 8 | 1 | 24/24, 24/24 | worst margin 0.05 (limit), drive about 1 At |
| 32 | 1 | 24/24, 24/24 | worst margin 0.018 |
| 64 | 1 | 1/24 | one R cannot supply 64 loops |
| 8 and up | 3.2 and up | fails | big R cores are worse, not better |
| 16, nu = 255 | 1 | passes at all drives 1..8 At | peak loop current 47-61 mA |
| 16, nu = 1023 | 1 | fails (S0 only reaches 0.24-0.29) | wire resistance and inductance scale with length |
| 16, nu = 4095 | 1 | fails (S0 0.00) | loop current 4 mA |

What this says: the rope read is easy while a sense wire passes through at most about 255 other cores. Loop current falls as the
wire gets longer, and at 1,000 cores it is too weak to switch S0. Disturb of unselected cores was zero in every row (the loop
current stays under their threshold), whether they start at ZERO or ONE. Large R cores do not help.

Consequence for 8 KiB (4,096 words of 16 bits): split into 16 groups of 256 words (a rope core with 16 sense wires, ones <= 16).
Per group: 256 R, 16 S0, group select. Totals: 4,096 R + 256 S0 + 16-way OR per bit (about 16 x 5 = 80 cores) + byte select = about
4,500 cores, and no data diodes. Compare R1 about 25,500, R2 about 13,000, R3 about 9,400 plus drivers.

Still unsimulated and not free: (1) the 4,096 R cores need word select. The cheapest route is the R3 style 64 x 64 select matrix
(about 4,100 big diodes and 128 power drivers), so the diode question is not gone, it moves to a few thousand low-count, high-current
junctions where area is cheap and germanium is not needed (Cu2O at 0.3-0.7 A with large plates is easier than 20 mA data diodes);
(2) the S0 to logic interface for 16 groups; (3) threading wire effort (65,536 bit positions, but only about half are ones, and
the wire is plain insulated copper from the stock list); (4) nu ceiling 255 is from my wire R and L guess (0.7 ohm and 1 uH per 255
cores), not a measurement.

### Decision (recommendation, until tested otherwise)
1. ROM organisation: **R5 core rope, 8 KiB, 16 groups of 256 words**, about 4,500 cores, no diode in the data path. Fall back to R4
   (2 KiB ROM plus tape streaming, about 6,650 cores) if the select matrix proves unbuildable. R1 and R2 are dropped: they need
   germanium (not 1890-buildable) or a 16-branch word core that Cu2O cannot drive.
2. Diode technology: not a data-path question any more. Only the word-select matrix and the clock/inhibit loops need diodes, with
   a large area and 0.3-0.7 A, where Cu2O or selenium plates are the baseline and the ratio needed is modest.
3. Size: 8 KiB resident ROM stays (user figure). The common core (1,900 words) plus one unit (about 900 words) fits.
4. Whole computer: CPU about 3,100-4,300 cores + 256 B RAM + 4,500 rope = roughly 12,000-14,000 cores, down from about 31,000.

### R5 word-select matrix (simulated)
Select path: row and column drivers give a voltage pulse through ONE Cu2O disc in series with an n-turn reset winding on the rope
core (`SEL_AREA=<cm2> SEL_N=<turns> SEL_V=<volts> sdloop chain rope k=16 fr=1 seed=S w=W`; the rope read of the section above
runs with this select loop in place of the ideal drive). 24 builds each, the book spreads x1 and x1.5, Cu2O at the fitted
NOMINAL curve (vk 0.43 V, 1.1 ohm cm2, 11 kohm cm2 reverse), selected diode 0.3 ohm and 0.5 uH of wiring:

| disc | turns | driver V | x1 | x1.5 | worst margin | peak current |
|---|---|---|---|---|---|---|
| 1 cm2 | 2 | 1.2 | 24/24 | 23/24 | -0.004 | 0.55 A |
| 1 cm2 | 2 | 1.6 | 24/24 | 24/24 | 0.018 | 0.84 A |
| 1 cm2 | 2 | 2.0 | 24/24 | 24/24 | 0.023 | 1.12 A |
| 1 cm2 | 4 | 2.0 | 24/24 | 24/24 | 0.014 | 1.12 A |
| 2 cm2 | 2 | 1.6 | 24/24 | 24/24 | 0.008 | 1.38 A |
| 0.5 cm2 | 2 | 1.6 | 24/24 | 24/24 | 0.002 | 0.47 A |

At 0.8 V the core is left with 0.1-0.36 of its flux, so 1.2-2 V is the working window. Result: **a single Cu2O disc of 0.5-1 cm2
and a 1.6 V pulse selects and reads a rope core with the 16 sense wires on it, at every build tried.** The limit is the peak
current, 0.5-0.85 A, because a voltage drive has no current limit. A current-limited driver would cut it; not simulated.

Not simulated, estimated: sneak and reverse leakage in the 64 x 64 matrix. A disc at 1 cm2 has about 11 kohm reverse; up to 63
such discs at about 0.6 V reverse bias leak 0.05 mA each, times 2 turns, about 0.1 mAt against a core threshold of 0.21 At
(0.05 % per core); the line driver sees about 3 mA of leakage in total. This is a few percent of the margin at worst, not a
failure, but the sneak-path structure (which lines float) is not modelled.

Updated decision: R5 stands. Needed diodes: 4,096 select discs of 0.5-1 cm2 (about 2,000-4,000 cm2 of oxidised copper, i.e. the
select side costs more copper plate than the data side would have), 128 line drivers delivering up to about 0.8 A for about
10 us. Germanium is not needed anywhere in the ROM.

Figure: figures/rope_rom_select.svg (select matrix and one sense wire).


## R5 restore: putting the read word core back to ONE

A rope core that has been reset to ZERO by a select must be returned to ONE before its next read; the first R5 runs did not do this.
`sdloop chain rope restore k=8 n=24 [w=1.5]` (env `REST_TB`, `REST_DS`, `REST_TC`, `REST_TCW`, `REST_DSET`) runs three phases on the
single-word model: select pulse (R to ZERO, S0 to ONE), S0 read by a reset pulse at 28 us (one level), set pulse on R at 56 us (two levels).
Results (`sim/rope_restore_results.txt`, 24 builds, 255 unselected cores per wire at ZERO or ONE, S0 4 turns):

| set pulse | spread x1 | spread x1.5 |
|---|---|---|
| 6 us, 0.6 At | 14/24 | 13/24 |
| 6 us, 1.0 At or more | 24/24 | 24/24 |
| 12 us, 0.6 At or more | 24/24 | 24/24 |

S0 is read to ZERO (0.000) before the set and stays there; R returns to at least 0.97; unselected cores do not move. The set pulse must come after the S0
read: the set induces a current in the sense loops that would reset S0, so it is harmless only once S0 is already ZERO.
A DC bias that restores R continuously (like the RAM bias) would not work: the restore would run while S0 still holds the word,
and with F0 spread of 11 % the bias window above F0 is narrower than the spread.

Hardware: one set winding of 1 turn per row (64 windings of 64 cores, about 0.6 to 1 A, 12 us), one more wire through each of the 4,096
cores, 64 set drivers, and the 64 row decode outputs delayed by 2 levels (about 130 more cores). Rows are enough because the other cores in the
row are already ONE and do not change.

**Correction (2026-12-27):** the 0.6 At set pulse above was found with 8 sense wires per word core. With the real 16 wires it fails (0/24); **1.0 At for 12 us (1.0 A in the one-turn set winding) passes 24/24 at book spreads x1 and x1.5**, also with the real line-driver select waveform (MATRIX.md, `sim/rope_wave_restore_results.txt`). Set drivers: 64, 1.0 A each.


## Status of the R5 decision (2026-12-29)
Done in simulation: rope read to nu = 255 (about 16 sense wires per word core), Cu2O select discs of 0.5 to 1 cm2 at 1.6 V, push-pull driven lines (floating lines fail: MATRIX.md), line-driver waveform with release undershoot, restore pulse 1.0 At for 12 us. Read budget 17 levels, which fits only with the memory data register (MEMORY_LATENCY.md). Still not simulated: the S0 to S3 chain on the rope's own S0 (the RAM sense chain is assumed), a current-limited line driver, the real wire R and L for nu = 255 (my guess 0.7 ohm and 1 uH), the threading procedure and its error rate, and about 2,000 to 4,000 cm2 of Cu2O plate (4,096 discs): the plate area and the pulse rating (0.5 to 0.85 A per disc) are the findings the material matrix flagged as above the assumed rating, so the Cu2O measurement experiment gates this decision. The fall-back stays R4 (2 KiB plus tape streaming).

## R5 ROM for the in-tick CPU (the baseline), decision 2026-12-29
Earlier text said R5 "fits only with the MDR". More exactly: it fits the in-tick CPU too, at a cost of 3 levels over R2 in the netlist mapper. All-in counts from `netlist_sim/cell_count.py` (register cells, reader trees, strobe trees counted, `data/hackvn_flags`):
| ROM read latency (levels after address) | T | CPU cores (best cell layout) |
|---|---|---|
| 14 (R2, germanium only) | 48 | 4,726 |
| 17 (R5 rope budget) | 50 | 4,914 |
Cost of R5 against R2 in the CPU: **+2 levels of T (about 4 percent slower) and +188 cores**. Rate at 28 us per level and about 3 ticks per instruction (estimate): R2 about 248 instr/s, R5 about 238 instr/s, both above the 180 instr/s the shop needs (SHOP_COMPUTER_NEEDS.md), margin about 32 percent for R5. The ROM itself: R5 about 4,500 cores against about 13,000 for R2, and R2 needs germanium diodes (no Cu2O). So **R5 stands for the in-tick CPU**: net about 8,300 cores fewer in the whole computer for 4 percent speed. The 17-level budget has no spare level in the in-tick design (T already includes it); the stage list in MEMORY_LATENCY.md is the place to trim (byte select 2 levels, 16-group OR 4 levels) if the row driver needs an extra level. If the Cu2O experiment shows the select discs cannot take the pulse, the fall-back R4 (2 KiB ROM plus tape streaming, about 6,650 cores) applies and the read budget must be redone.

## Measured instruction rate (2026-12-29, kernel tick and instruction counts from `netlist_sim/data/K*.prog.txt` and README.md)
At 28 us per level. MDR wait-tick increases from MEMORY_LATENCY.md (pred rule; K4 uses the exact +84 %, the others are the always-wait-class figures measured per kernel).
| kernel | ticks | instructions | ticks/instr | in-tick R5 (T 50) instr/s | MDR (T 30) instr/s |
|---|---|---|---|---|---|
| K1 | 26,475 | 9,929 | 2.67 | 268 | 240 |
| K2 | 29,730 | 10,686 | 2.78 | 257 | 227 |
| K3 | 7,979 | 2,784 | 2.87 | 249 | 220 |
| K4 | 90,286 | 34,529 | 2.61 | 273 | 247 |
| K5 | 671,636 | 252,130 | 2.66 | 268 | n/a |
| K5fast | 220,127 | 80,712 | 2.73 | 262 | 231 |

Ticks per instruction are 2.6 to 2.9, not the 3 assumed before, so the earlier estimates (240 and 215 instr/s) were about 10 percent low. The in-tick R5 CPU runs **249 (K3) to 274 (K4) instr/s**, 38 to 52 percent above the shop's 180; the MDR variant would run about 220 to 247, 22 to 37 percent above. The decision to keep the in-tick CPU stands (the user's call, with more margin than first stated for the MDR). Caveat: kernels are test workloads, not the shop control program (SHOP_COMPUTER_NEEDS.md); the real rate depends on its instruction mix.
