# Sense chain for a core-plane RAM

Question: can the few-tens-of-millivolt signal from a coincident-current core
plane (MEMORY_PLANE.md) be turned into a logic-level ONE or ZERO using only
parts this design already has: cores, diodes, the two-phase clock?

Code: `sim/src/sense.rs` (`sdloop chain sense`, `sensesearch`, `sensetry`).
Results: `sim/sense_ge_2.txt`, `sense_ge_0.7.txt`, `sense_cu_2.txt`,
`sense_cu1_0.7.txt`, `sense_cu3_0.7.txt`.

## What is modelled

    plane (not simulated)  -->  sense wire  -->  S0  -->  S1  -->  S2  -->  S3 (logic core)  -->  S4 (load)
    emf source e(t)             R, L            small cores of growing size      book constants

* **Plane.** Not simulated (the core model cannot produce half-select noise;
  see MODEL.md). The plane is a voltage source in the sense wire: a half-sine
  pulse, 2 us wide, with the book's worst-case peak: ONE 73 mV and ZERO 24 mV
  for a 64 x 64 plane (eq. 23.3, `plane.rs`). Real pulses are not half-sines
  and the ZERO output is partly bipolar noise; this is a simplification.
* **Sense loop.** A winding of Ns turns on S0 in series with R and L and
  **no diode** (new `Diode::Short` and a per-loop emf `Net.emf` in the solver).
  Because the loop is bipolar, the clock reset of S0 also drives current round
  the sense wire; that loading is in the model.
* **S0, S1, S2.** Smaller versions of the standard core. A core of linear
  scale s has flux 0.32 s^2 uWb, threshold 0.21 s At, Gs 0.5075 s At us
  (area ~ s^2, magnetic path ~ s, same material). Their clock drive is a free
  parameter (up to 6.5 At, twice the logic cores' 3.26 At).
* **Stages.** One diode loop between each pair; output turns on the sender,
  input turns on the receiver. S0 is set by the sense pulse in phase 0, then each
  core is reset into the next one in phase 1, 2, 3, 4. Two-phase clock, 14 us,
  trapezoid, as everywhere else.
* **Spreads.** Random builds at the book's spreads for flux, F0, Gs, drive, diode drop
  and loop R; sense line R varied 20 %.
* **Search.** Random local search on scales, turns, drive and loop L, scored on
  the nominal build; then 30 random builds. 2500 iterations each. Parameters hit
  their limits (output turns 80, drive 6.5 At, loop L 0.5 uH), so a better
  design may exist with more room.
* **Measure.** For each build, the smallest sense peak that gives a full output
  (S4 at least 90 %) and the smallest that leaks (S4 at least 10 %).
  Headroom = 73 mV / smallest full-output peak, and (smallest leaking peak) / 24 mV.
  Both should be above 1.

## Results

| diode | sense line | nominal ONE / ZERO headroom | random builds passing | worst headroom (pass only) |
|---|---|---|---|---|
| germanium | 2 ohm, 3 uH | 1.11x / 2.21x | 28 of 30 (two never fire) | n/a |
| germanium | **0.7 ohm, 1 uH** | **1.64x / 1.63x** | **30 of 30** | **1.46x / 1.46x** |
| Cu2O 0.2 cm2 | 2 ohm, 3 uH | fails | 0 of 30 | |
| Cu2O 1 cm2 | 0.7 ohm, 1 uH | fails | 0 of 30 | |
| Cu2O 3 cm2 | 0.7 ohm, 1 uH | fails | 0 of 30 | |

Germanium, 0.7 ohm design (all numbers from `sense_ge_0.7.txt`):

| core | scale | flux | threshold | turns (in / out) | clock drive |
|---|---|---|---|---|---|
| S0 | 0.169 | 9 nWb | 0.036 At | sense 4 / 80 | 6.5 At |
| S1 | 0.622 | 124 nWb | 0.131 At | 17 / 80 | 6.5 At |
| S2 | 0.853 | 233 nWb | 0.179 At | 10 / 63 | 6.5 At |
| S3 | 1 (book) | 320 nWb | 0.21 At | 4 / 31 | 3.26 At |

Fluxes after each stage at 73 mV: S0 100 %, S1 19 %, S2 44 %, S3 100 %, S4 100 %.
S1 is only partly set; the next stages restore it (the restoring behaviour of
the book's chain). The loop inductance is 0.5 uH, which means very short wires
between the small cores.

What it says in plain terms: at the 64 x 64 book numbers, the chain fires fully for a
sense peak above about 45 mV and passes less than about 39 mV as ZERO,
with germanium diodes and a sense line of 0.7 ohm. With 2 ohm it just works (1.1x) and
two builds in 30 do not fire at all. A smaller plane helps: at 16 x 16 the same
equation gives ONE about 97 mV and ZERO about 0, which is a wide window for
this chain (for the 0.7 ohm design, full output needs about 45 mV).

## Copper oxide does not work here yet

Three searches (disc area 0.2, 1 and 3 cm2) all fail at the hand-off into
the logic core S3 or earlier. A trial of the germanium design with a 3 cm2 disc
shows S0 only half set at 73 mV and S1 almost nothing: the loop currents are large
(75 mA) but go into the junction capacitance (0.02 uF/cm2 in `cuox.rs`),
which is large next to the 80-turn windings' emf. That is only a guess at the
cause. Open ideas: much lower capacitance discs, S0 -> S1 with a lower
turns ratio and more stages, or keep germanium (point contact) for the sense
chain only. The copper-oxide capacitance and knee are model assumptions
(see experiments/EXPERIMENT_COPPER_OXIDE.md), so this result is not a measurement.

## What is not covered

* Plane waveform (we use a half-sine) and noise polarity (we use positive).
* Sense wire R and L were assumed. 0.7 ohm is about 30 m of 1 mm copper wire,
  which will not thread through small cores, so treat 0.7 ohm as the
  low end; a 16 x 16 plane has a much shorter wire.
* Reset of the plane cores and the plane's read/write drive (the reflected load
  on the plane's own drive is not modelled).
* Ferrite is not an 1890s material (iron oxide with zinc/manganese oxides
  sintered at about 1200 C to a rectangular loop); this is a process question
  for MEMORY_PLANE.md, not answered here.
* Power: three clock windings at 6.5 At for each of the 8 sense chains.
