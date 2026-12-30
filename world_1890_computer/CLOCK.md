# Clock and drive: can an LC oscillator be the clock?

Simulated with `sim/` (`sdloop chain clockshape`, `clockspeed`; outputs `sim/clockshape_*.txt`, `sim/clockspeed_results.txt`). Test circuit: the full register bit (REGISTER.md), N1=31, N2=6, L=60 uH, inhibit 8, S=0.9. "Peak N0" is the peak drive in units of 0.1125 At (the book design is a flat pulse of 29 = 3.3 At; with a 29-turn drive winding, peak current = 0.1125 A x peakN0/29).

## What the book design asks for

- Two phases, 14 us each (35.7 kHz two-phase), flat-topped 12 us current pulse with 2 us rise: ideal current source of about 0.11 A through 29 turns per core, even cores on one phase, odd cores on the other.
- Energy per core per switch is about 1 uJ (flux 0.32 uWb, N0 x emf about 2 V, 0.11 A, about 5 us), so about 35 mW per core at 35.7 kHz if every core switches: about 5 W for 150 cores.

## Waveform: flat pulse vs half-sine (14 us phase)

Drive amplitude range in which the register bit works (margin at least 0.5), found by scanning:

| Waveform | Germanium | Copper oxide 0.2 cm2 |
|---|---|---|
| Flat pulse, 12 us | 28 to 170+ (no upper limit found; the model's ideal driver does not penalise overdrive) | 27 to 37 only (about +/-16%) |
| Half-sine, 14 us | about 55 to 170+ | about 41 to 110 (ratio about 2.6) |

So for copper oxide the sine is much more forgiving than the flat pulse: overdrive with a flat top (long time at high current) is what breaks it, and a sine only spends a short time near peak. Edges are from scans at 1 to 10 turn steps; exact edges are not precise.

## Frequency

- Flat pulse: works unchanged at every phase length tried (14, 28, 56, 112 us: 4.5 kHz two-phase), same current (margin 0.80 to 0.85). Slower is free, as long as the edge is fast (2 us).
- Half-sine: works at lower frequency only if the peak current grows in proportion to the period. Windows found:

| Phase (sine frequency) | Copper oxide, peak N0 (29-turn winding current) | Germanium |
|---|---|---|
| 14 us (35.7 kHz) | about 41 to 110 (0.16 to 0.43 A) | about 55 up |
| 28 us (17.9 kHz) | about 80 to 220 (0.31 to 0.85 A) | about 130 up |
| 56 us (8.9 kHz) | about 170 to 400 (0.66 to 1.55 A) | about 220 up |

The rule behind it: the slope of the drive at its zero crossing must stay about 0.06 A/us per 29-turn winding (about 1.7 At/us). Reason (my reading of the model, not separately tested): a core switches at a rate set by how far the drive is above threshold; a slow ramp switches it slowly, and the emf it hands to the diode loop (N1 times flux rate) falls below the diode drop, so the transfer fails. With a window of about x2.6 in amplitude, the amplitude of the oscillator needs to be held to better than about +/-25%.

## LC oscillator: what it can and cannot do

- An LC tank is a good fit for the waveform: a sine at 9 to 36 kHz with amplitude held within about +/-25% works in simulation (peak current scaled to frequency as above). Because the window is wide, an amplitude-regulated tank is not needed to be precise.
- A tank by itself does not oscillate; it needs an energy source with gain or negative resistance. 1890s options (dates checked by web search):
  - High-frequency alternators: Tesla (1891, about 15 kHz), Salomons and Pyke (1891, about 9 kHz), Parsons and Ewing (1892, about 14 kHz), Siemens (about 5 kHz). A tuned tank after the alternator would clean up its waveform. These are in range of 9 to 17.9 kHz in the table.
  - Singing arc: Elihu Thomson noticed a carbon arc shunted by a tuned circuit sings (patent 1892); Duddell studied it in 1900 and it ran at audio frequencies up to about 30 kHz. It is self-excited, but arcs are noisy in amplitude and frequency and wear carbons; the amplitude window above is what makes this plausible.
  - A tube oscillator (1913) is not available (needs a vacuum, filament, grid).
- Two phases from one sine: positive half-cycles go through a rectifier to the even-core winding string and negative half-cycles through another rectifier to the odd-core string. The rectifiers would carry 0.3 to 1.5 A peak, so copper oxide discs of roughly 2 to 10 cm2 (copper oxide data in RECTIFIERS.md: 0.4 to 1 A/in2). NOT SIMULATED.

## Finite source impedance (new; `sdloop chain clockdrive`)

The driver is now a half-sine voltage source behind an inductance Ls (uH) feeding the real core strings, with the reflected emf of every driven core (29 turns, dphi/dt) subtracted, and a rectifier that does not let the current go negative (ideal, no forward drop). 17.9 kHz (28 us phase), copper oxide N0=130 (peak 0.50 A), germanium N0=170 (0.66 A). Register bit: even-phase string 5 cores, odd-phase string 8 cores; Ls is the choke of each string.

| Ls | 30 | 100 | 150-200 | 300 | 400 | 1000+ |
|---|---|---|---|---|---|---|
| Germanium margin | 0.00 | -0.11 | -0.13 | 0.64 | 0.86 | 0.85 |
| Copper oxide margin | 0.00 | -0.12 | -0.17 | -0.18 | 0.78 | 0.79-0.84 |

(Ideal current source: 0.85.) So the register needs about 300 uH (germanium) and 400 uH (copper oxide) for its 8-core string: **about 40 to 50 uH per core in series**.

Scaling check: with a multiplier of 4 on the reflected emf (as if the strings were 4 times longer) the thresholds move to about 1200 (germanium) and between 1200 and 2400 uH (copper oxide), so the rule is roughly linear in the number of cores. A hand estimate agrees: each switching core takes 29 turns x 0.32 uWb = 9.3 uWb-turns out of the choke; allowing 30% droop of a 0.5 A current gives about 60 uH per core.

What this means for the tank:
- The string is a choke in series: Ls of about 50 uH per core, and the reactive voltage at the peak current is V = omega x Ls x I0, about 2.8 V per core at 17.9 kHz and 0.5 A (the voltage scales as frequency x current, which is flat in this design because the required current grows as the period: V per core is about the same at any frequency).
- So a string of 8 cores: about 400 uH, 22 V; 30 cores: 1.5 mH, 85 V; 100 cores: 5 mH, 280 V (too high for fine-wire windings); 1000 cores in one string would need about 2.8 kV. So cores go in many parallel strings of roughly 20 to 40 cores, each with its own choke, all fed from one common sine voltage (all choke voltages are in phase). A 1000-core machine is about 25 to 50 strings, so the source supplies about 12 to 25 A peak at about 100 V: a few tens of watts real power (about 35 mW per core), several hundred VA reactive.
- A capacitor in series with each choke can make the string series-resonant at the clock frequency (so the source only supplies the real power): for 400 uH at 17.9 kHz, C = 1/(omega^2 L) about 0.2 uF; a 1.5 mH string about 0.05 uF. These sizes are within paper or mica foil capacitors at 100 V.
- Not modelled: forward drop and recovery of the rectifier discs (they carry the full 0.5 A or more), winding resistance, and the mutual coupling between strings sharing a source.

## Not modelled (open)

- (Done above: finite source impedance.) Remaining: rectifier drop, winding resistance, coupling between strings.
- Frequency and amplitude noise from arc or alternator, wiring inductance, and loading of the rectifiers.
- Power: about 5 W for 150 cores at 35.7 kHz in the simple estimate above; the sine needs more peak current at lower frequency, but the energy per switch is set by the core, not the drive, so total power should be similar. Not computed.

## Multi-phase clock study for stored-cell registers (2026-12-20; estimates plus the mapper, nothing new simulated)

Question from NATIVE_CARRY.md: would stored-cell registers (REGISTER.md) need more than two clock phases?

**No.** The register bit of REGISTER.md is a 2-core ring that circulates once per two-phase cycle, with a write at any cycle and a read at any cycle (tested with random write/read words and with clock stops). Its output Q is the stored bit on every cycle, so a consumer reads it at whatever depth it needs, with only the parity of its phase to respect. No third phase is needed.

What it does need:
1. **A tick strobe.** Every core in the logic evaluates every phase. With ring registers the logic is a continuously evaluated circuit of the current register contents, so a write enable would repeat every cycle (PC <= PC+1 again and again). Writes must be ANDed with a one-shot pulse once per tick (T = 26 phases), taken from a delay chain of about 26 cores with one tap per register, driven by a small ring counter of period T (about 13 cores) or by an existing state bit. About 40 cores.
2. **Write after last read.** The register must change only after its last consumer has read the old value in this tick (the mapper's `lastread`, plus the 2 to 3 phases of write gate and ring core).

Mapper experiment (`NATIVE_RING=<margin>`): the register input is padded only to `lastread + margin`, not to T.
Hack-vN with registered flags: 2,950 cores -> 2,211 (margin 0), 2,217 (1), 2,248 (3), 2,283 (5). Without registered flags
the prefix-carry CPU: 3,932 -> 3,375 at margin 3. These counts leave out the ring registers themselves.

Cost of the ring registers: about 9 cores per bit (ring 2, reader 1, R/S gates 3, delay 1, shared copies 2)
for 55 bits = about 500, minus the hold muxes they replace (about 2 cores per bit, 110), plus the strobe (about 40).
**Net: about 2,950 - 700 + 430 = about 2,700 cores, a saving of about 250 (8 percent).** Less than the 450 guessed
earlier, because the padding is not removed entirely. Not worth the design risk until nothing larger remains.

### Size of the clock network (hand estimate from the numbers above)
- Choke per core about 40 to 50 uH, strings of 20 to 40 cores (about 1.5 mH, 85 V peak at 17.9 kHz, 0.5 A),
  so the 2,950 logic cores need about 100 strings fed from one sine source of roughly 50 A peak at 85 V.
  The RAM is driven through its select matrix, not by the clock strings.
- Power: 1 uJ per core switch (above). Every logic core switching every phase would be about 35 mW per core,
  about 100 W; only cores whose signal is ONE switch, so 30 to 50 W is a guess, not a result. Fraction of cores
  that switch has not been measured; it can be counted from a simulation of the netlist.
- Winding labour is probably the larger cost: about 29 clock + 31 output + 6 per input turns, about 70 turns per core
  x 3,000 logic cores = about 200,000 turns on small cores (hand winding, or a winding machine, which is another
  machine to build and to count). Not in any current estimate.

## Update 2026-12-28: the clock of the demo and of the CPU run

The earlier sections study an LC oscillator and a half-sine drive with the book's 29-turn windings. The demo does not use that.
* **Demo clock driver (`sim/src/clockdrv.rs`, DEMO.md):** an unregulated MOSFET switch with a series resistor from +100 V (150 ohm gives about 0.66 A for a 2x-threshold core, 75 ohm about 1.3 A for 3x),
  clock winding N0 = 10 turns, on-time at least 9 us in a 14 us phase, a string choke of about 10 uH, and a UF4007 flyback diode. The drive is a switched, current-limited pulse, not a half-sine. The clock must scale with the core threshold
  (about 34 units, 3.8 At, at the model threshold; about 110 units at 3x).
* **CPU analog run (netlist_sim/ANALOG.md):** one clock string per logic level with its own amplitude spread (11 %), 14 us phase, 2 us rise (1 us in the fast corner). A two-phase A/B clock, the real driver impedance and the distribution network are NOT modelled there.
  Clock amplitude alone made no difference to the weak inhibit output (0.54 vs 0.56 for NOT); the weak output had another cause (ANALOG.md). With one loop per inhibit winding the CPU needs 45 units (see below).
* **Still open:** clock distribution for about 3,600 cores in 38 levels (each level's string current, winding resistance and coupling between strings), and the real timing of the 38 level strobes. The 11 % per-level spread is the book's drive spread, not a measured driver.
* The power estimates above (35 mW per core if every core switches) were for book cores; demo ribbon cores have about 14.4 x the flux, so recompute before sizing a supply.

* **Update (end of 2026-12-28): the CPU run now wants 45 units (5.1 A-turns, 0.51 A at 10 turns)**, with 5 diodes per loop and one loop per inhibit winding; at 34 units some OR and delay cores fall to 0.4-0.75 of full when a sender drives two loops, and at 45 units with 3 diodes ZERO noise appears. The driver of the demo (150 ohm from 100 V gave 0.66 A for a 2x core) must be rechecked for this current, and the loop peak of 0.45-0.5 A is at the 1N4148's 450 mA repetitive rating.

* **Driver check for 0.51 A (2026-12-29, hand estimate, not simulated):** from +100 V with about 8 V lost in the MOSFET, winding and choke, 0.51 A needs about 180 ohm in series (the 56 to 180 ohm set of BOM.md covers it). Dissipation in the resistor is about 47 W while on; at 9 to 12 us on in a 28 us cycle per channel that is about 15 to 20 W average, so use 25 W or more of wirewound resistor or a constant-current stage. The loop peak is still at the 1N4148 repetitive rating, so a CPU build wants diodes rated above 0.45 A (material_matrix/MATERIAL_MATRIX.md).


## Energy-recovering drive for long strings (2026-12-30; `sdloop sinedrv`, `sim/sinedrv_results.txt`)

Why: the series-resistor driver (clockdrv.rs) needs 100 V and about 3.5 W per 56-core string, 301 W for the CPU against 142 W of core energy. The sine bus with a choke per string (above) was only sized for 8 to 30 cores; this run does it for the strings of 28 to 70 cores that `gen_cpu.py` now produces.

Model: sine source V sin(2 pi t / 56 us) -> choke Ls -> rectifier disc (0.5 V + 2 ohm) -> NC book cores of 29 turns in series (0.15 ohm of wire per core, 5 uH wiring), cores reset each cycle by the other phase. **Loaded flip law (assumption, not yet checked in the loop simulation):** a core in a working loop flips at Phi / 8 us when the string gives the nominal 5.1 At (45 units), linearly in (F - F0): the loop, not the core, limits the speed. The first version of this model let the cores flip freely at the threshold (0.21 At), which flips them at 0.02 A and says nothing about the loops; it was discarded.

| cores per string | Ls (first rule: 123 mH / NC; replaced below) | bus peak | all flipped by | peak current | cores / source energy | source power per string |
|---|---|---|---|---|---|---|
| 28 | 4.4 mH | 60 V | 21.3 us | 0.177 A | 0.82 | 0.61 W |
| 56 | 2.2 mH | 48 V / **60 V** / 72 V | 22.2 / **19.4** / 17.6 us | 0.136 / **0.229** / 0.321 A | 0.91 / **0.83** / 0.75 | 0.94 / **1.21** / 1.50 W |
| 70 | 1.76 mH | 60 V | 20.1 us | 0.211 A | 0.86 | 1.33 W |

* **About 21 mW per core average at 60 V peak; efficiency 0.8 to 0.86** (series-resistor driver: about 0.46). CPU 4,873 cores: about 102 W (301 W with resistors); all clocked cores of the machine (CPU, memsel, memout, S0 and sense: 6,899) about 145 W; the 122 strings with resistors would be about 430 W.
* **Amplitude tolerance is tight:** at 48 V peak (minus 20 percent) the string current is 0.10 to 0.13 A, below the 0.176 A nominal; the rule is the bus amplitude within about 10 percent (the whole-CPU analog run tolerated about 11 percent per level on the clock). At 72 V (plus 20 percent) the current is 0.32 A and the efficiency 0.75.
* Sensitivity at 56 cores, 60 V: wire resistance doubled (0.30 ohm per core) efficiency 0.77, flip by 19.5 us; slower loop flip (12 us instead of 8) by 21.6 us; rectifier 1 V instead of 0.5 V efficiency 0.81; Ls plus or minus 20 percent flip 18.4 to 20.3 us, peak 0.19 to 0.28 A.
* Flip is complete 19 to 21 us into the 28 us phase, which leaves 7 to 9 us before the next phase; the demo's clock was 14 us per phase with a 2 us rise, so this timing is the book clock of this file (17.9 kHz), not the demo's.
* Choke: 2.2 mH carrying 0.23 A peak stores about 58 uJ, about the same as the string's cores take per cycle (about 50 uJ): the choke is a real component (iron core with a gap, several hundred turns); one per string, 122 of them; the rectifier disc carries 0.23 A peak (Cu2O experiment gating, as for the select discs).
* **Not done:** the loop-level check (whole-CPU analog run with this sine waveform, per-string amplitude and flip-time spread, the strings' mutual coupling through the bus), alternator or arc source, bus regulation to 10 percent, starting transients and the phase relation between the two strings.

### Whole-CPU analog run with the sine drive (2026-12-30; `netlist_sim/run_sine*.sh`, `NS_ASINE=1`, `runs/sine*_*.txt`)
`analog.rs` can now drive each level's cores from a sine bus instead of the ideal mmf pulse: per level the cores are split into strings of at most 70, each with a choke, a rectifier (0.5 V, 2 ohm) and wire (0.15 ohm per core); the string current follows `Vs - emf - i R` with the real emf of the cores' flux change; chokes spread +-10 percent per string and tick; phase 28 us; 4 ticks of K1 (levels of about 95 cores give 2 strings). **Core and loop: the book core (0.32 uWb, 29/31/6/8 turns) with the loop scaled as DEMO.md describes (loop R, L and diode drop 14.4 times lower: 0.3 ohm, 4.9 uH, one diode drop of about 0.24 V at the loop current).** With the unscaled demo loop (5 silicon diodes, 70 uH) the book core does not work at all (weakest ONE 0.04; the loop emf 31 x 0.32 uWb over 8 us is about 1.2 V against a 3.5 V diode stack): **the 1890 loop needs a rectifier that drops about 0.24 V at 0.15 A, which no silicon or Cu2O stack in the matrix gives; this is a pre-existing gap, not caused by the sine drive.**

| clock | corner | result (2 to 4 sampled ticks) |
|---|---|---|
| ideal pulse, 45 units, 14 us phase | slow | **fails** (weakest ONE 0.36 to 0.39, 394 wrong reads of 13,700 in 4 ticks): too short for the book loop |
| ideal pulse, 45 units, 28 us phase | slow | **0 wrong**, weakest ONE 0.71 |
| ideal pulse, 28 us | fast / random 1 / random 2 | 2 ticks with wrong reads each (30 to 46 wrong reads of 6,800; ZEROs read as ONE, strongest ZERO 0.9 to 1.0) |
| **sine, 60 V, first choke rule (123 mH / cores)** | slow | 0 wrong, weakest ONE 0.86; but string peak currents 0.07 to 0.47 A |
| sine, 54 V / 72 V, first rule | slow | 0 wrong (weakest ONE 0.69 / 0.86 delay) |
| sine, 48 V, first rule | slow | 2 wrong (weakest ONE 0.53 to 0.60): **minus 20 percent amplitude fails** |
| sine, 60 V, first rule | fast, random 1 | 2 ticks wrong each (34 and 12 wrong reads), like the ideal pulse |
| sine, choke at least 6 mH | slow | **fails** (strings underdriven, peak 0.17 A, weakest ONE 0.0 to 0.2): too much choke for short strings |
| **sine, 60 V, second rule: Ls 3.5 mH up to 14 cores, minus 36 uH per further core (1.5 mH at 70)** | slow | **0 wrong**, weakest ONE 1.00 NOT / 1.00 inhibit / 1.00 OR / 1.00 delay, strongest ZERO 0.20; string peaks 0.26 to 0.53 A |
| second rule, 66 V | slow | 0 wrong, same weakest ONE |
| second rule, 60 V | fast, random 1, random 2 | 2 ticks wrong in each (fast 27 wrong reads, random 1 8, random 2 4) |

Reading: (1) **the sine clock works as well as an ideal constant pulse of the same strength and phase, in this model**: slow corner clean, and the fast and random builds show the same kind of wrong reads with the ideal pulse (the scaled book loop itself has too little margin at the fast corner: that is a loop-tuning problem, not a clock-drive problem). (2) The first choke rule (123 mH / cores) over-drives short strings; the rule above holds the peak at 0.25 A in `sinedrv` and 0.26 to 0.53 A in the whole CPU (the larger values come from strings of 50 to 70 cores with the +10 percent spread and the loops loading the cores). (3) 54 V to 72 V all clean at the slow corner with the first rule; minus 20 percent (48 V) fails. (4) The 28 us phase is essential; the 14 us phase of the demo does not give the book loop enough time.
Not done: fast-corner and random-build tuning of the scaled book loop; string current spread (0.26 to 0.53 A) could be narrower with a per-string choke trim; whole-machine coupling through the shared bus; more than 2 to 4 sampled ticks per run (a tick takes 2 to 4 minutes with this model).
