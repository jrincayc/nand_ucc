# Core plane (coincident-current) memory: how big can a plane be, and can the logic read it?

See CORES.md for the choice of core material (the logic cores are metal tape, not ferrite).


Tool: `sim/src/plane.rs` (`sdloop chain plane`), output `sim/plane_results.txt`.
Source of the numbers: Meyerhoff, ch. 23 "The Coincident-Current Memory" (H. C. Goodman), eq. 23.3 and table 23.2, a 1950s ferrite core (General Ceramics S-1, size 294). Not our material: ferrite made from 1890 stock is the largest open risk (TECH_GAPS G16). The simulator in `net.rs` cannot be used for the half-select noise: its reversible flux is the same for a ONE and a ZERO, but the noise that limits a plane is the *difference* between them (the book's "delta voltage"), so the measured book numbers are used.

## Book numbers (S-1 core, per sense-wire turn)

Undisturbed or read-disturbed ONE about 120 mV (switching 1.25 us, peak at 0.9 us); ZERO about 9 mV; half-selected core output 5.5 to 8 mV (the two on the selected row and column that do not cancel); delta noise 0.5 mV per remaining half-selected core. Square-loop ratio 0.85 to 0.97, disturbed-signal ratio 20 to 100 (10 is the low end that systems are still designed with). The sense wire is threaded through the cores in alternating polarity so that the half-select noise cancels, incompletely.

Worst-case plane output (eq. 23.3): ONE = V1 - 2 Vnz - (n-2) Vd; ZERO = Vz - 2 Vnz + (n-2) Vd.

| Plane | ONE out (mV) | ZERO out (mV) | ONE/ZERO | Planes for 32,768 bits |
|---|---|---|---|---|
| 16 x 16 | 97 | 0 | very large | 128 |
| 32 x 32 | 89 | 8 | 11 | 32 |
| 48 x 48 | 81 | 16 | 5 | 15 |
| 64 x 64 | 73 | 24 | 3.0 | 8 |
| 80 x 80 | 65 | 32 | 2.0 | 6 |
| 128 x 128 | 41 | 56 | 0.7 (fails) | 2 |

The book's own design example (64 x 64, 4096 words, ONE 50 mV minimum, ZERO 5 mV, delta 0.2 mV) gives 27.6 mV against 7.4 mV, and says a sense amplifier that tells 20 mV ONEs from 10 mV ZEROs is easily obtained. That is the same shape as a 4 KiB memory (8 planes of 64 x 64) for Hack-vN.

## A worse core shrinks the plane quickly

Largest plane side with ONE at least twice ZERO:

| delta (mV) \ Vz (mV) | 9 | 15 | 25 | 40 |
|---|---|---|---|---|
| 0.2 | 198 | 178 | 145 | 95 |
| 0.5 | 80 | 72 | 59 | 39 |
| 1.0 | 41 | 37 | 30 | 20 |
| 2.0 | 21 | 19 | 16 | 11 |
| 4.0 | 11 | 10 | 9 | 6 |

So a ferrite with 4 times the delta noise of the S-1 core (a plausible first try from our own kiln) means planes of about 20 x 20, 80 planes for 32 kbit, and 80 sense channels. Plane size can be traded against the number of sense stages, but every plane needs its own first-stage core.

## The sense path is the real problem (no transistor)

- Signal per turn is 73 mV (ONE, net) at 64 x 64. A diode loop needs the signal above the diode knee (germanium about 0.2 V, copper oxide about 0.43 V), so **the sense wire cannot feed a diode loop like a logic stage**, and putting several turns of the sense wire through every core makes it worse (the current in the sense wire flows through every core of the plane).
- The sense current is limited: it flows through all n x n cores as extra mmf. If it must stay below about 10% of the full-select write current Iw (assumed 0.3 A for a small ferrite core, not taken from the book), the plane can hand about 30 mA at about 73 mV for 1 us to the sense wire: about 2 nJ.
- A logic core switches with about 0.21 At x 0.32 uWb = 67 nJ (the cores of the simulated design). So about **30 times power gain** is needed between the sense wire and the first logic core.
- That can come from a diode-free first-stage sense core (a small core with a low threshold, between the ONE and ZERO currents, which is the discriminator instead of the diode), followed by one or two pulse-amplifier stages that grow the core size by about 3 to 5 times per stage. Cost: one small-core chain per plane, a core of about a tenth of the logic core's volume (in the order of 1 mm), and a discriminating threshold that has to be set within a window of about plus or minus 30% (ZERO is already one third of ONE at 64 x 64; much better at 32 x 32).
- Not simulated. A real simulation needs the network solver extended to a diode-free (bipolar) loop and to injected noise emf, and a model of the plane wire resistance (a fine sense wire through 4096 cores is tens of ohms, which cuts the current below 30 mA and the energy further).

## Other costs of the plane (not yet worked)

- Drive: read/write current of about Iw per line, tolerance about 10% (book eq. 23.4 to 23.18: the allowed read/write current tolerance trades against the inhibit current tolerance), staggered or post-write disturb timing; and a switched current driver per row and column (core selection matrix or diode matrix). 64 + 64 lines per plane set.
- Inhibit winding through every core on write, an extra winding on every core and a driver per plane.
- Threading: a plane is three or four wires through each core (X, Y, sense, inhibit; two when the sense wire doubles as inhibit): 4096 cores times about four wire passes for 64 x 64. A machine for threading planes is a part type that has to be designed.
- Core selection by tests: pulse test programs for disturbed ONE and ZERO signals per core, so a core tester and sorter are part types (they already appear in MATERIALS_1890.md).

## What this means for the computer

- A 4 KiB RAM is 8 planes of 64 x 64 (32,768 cores) for a good ferrite, or about 80 small planes for a poor one. Not 295,000 ring-register cores, and not tens of thousands of diodes. Cores are one per bit, no diodes in the plane.
- Program storage is better on tape or cards with a small loader (as in MATERIALS_1890.md); only working RAM goes in planes. For the pilot a few hundred bytes of RAM would need 8 planes of 16 x 16 and no sense problem.
- The sense chain is a new item for TECH_GAPS: needs small cores or an alternative detector.

## Next

1. Extend the solver with a diode-free loop and noise emf, and simulate memory core, sense wire, first-stage core and one amplifier stage for ONE and ZERO worst cases, with the wire resistance and inductance.
2. Remap the CPU to native inhibit/OR gates (the NAND-first mapping is the wrong start).
