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
