# Computer brainstorm, v0.1 (2026-12-15)

Nothing here is designed or simulated. Figures marked "guess" are unchecked estimates.
Meyerhoff (1960) has not been read for this draft.

## 1. What it has to do (from INTERFACE.md and LATHE_ELECTRICAL.md)
- Count axis pulses at up to 600/s (1.7 ms apart), two or three axes moving at once.
- Lathe: about 33 outputs and 11 or more pulse/contact inputs, plus the carriage's. Arm and car add more.
- Switch 24 V loads, including a 7 A, 20 ms selector pulse and a 9.3 A detent pull-in.
- Run touch-search sequences and fault handling; hold and copy the program (about 10^6 bits, TECH_GAPS G2).
- It must also run replication (decided 2026-12-15). Several computers are allowed, preferably identical
  hardware with different software.

Metric: the project measures bits of description. Favour few part types and short process recipes;
speed only has to clear a floor. The netlist and wiring list are data.

## 2. Logic families
| Family | Parts | Gain for | Against |
|---|---|---|---|
| Core-diode pulse amplifier | square-loop core, windings, diodes, resistor | restores signal, inverts, stores a bit per phase | needs good diodes and core material |
| Parametron (Goto 1954) | 2 nonlinear cores, capacitor, resistors, couplers | no diodes; majority logic | needs pump at twice signal frequency, gated in 3 phases; slow with a mechanical pump |
| Fluidic or pneumatic (1960s) | channels and diaphragms in plates | made by the machine shop; no exotic material | slow; clean air; electrical interface |
| Vacuum tube | lamp-industry glass, filaments, vacuum | well understood, gives amplification | hard to build by machine; life; heater power |
| Relay | stock 1890 | simple; good for interlocks and power | wear, speed |

Fluidics (and tubes) are allowed by the technology rule and are worth one sizing pass as a comparison.

Update: Meyerhoff's parallel amplifiers are driven by current pulses from high-impedance drivers; his
series amplifiers by a voltage source (see MEYERHOFF_NOTES.md). An alternator is a voltage source, so
the series family may suit 1890 better. Simulate both.

## 3. Diodes
- Copper(I) oxide: oxidise copper blanks in a furnace, strip the black CuO, add a soft metal contact.
  Few volts reverse per element (series stacks), large capacitance (keep the area small), sensitive to
  copper impurities, ages. First choice.
- Selenium: higher voltage per element (about 25 V, unchecked); supply and forming process less simple.
- Point contact (galena, carborundum): each one needs adjusting. Poor for thousands.
- Thermionic (Edison effect): fallback.

## 4. Core material (the largest risk: TECH_GAPS G16)
- Mg-Mn ferrite: iron oxide, manganese dioxide, magnesia; press and fire. Fits mass production.
  Risk: recipe, firing atmosphere and temperature control.
- 50 Ni-Fe tape: melt from stock nickel and pure iron, roll thin (about 50 to 100 um, guess),
  anneal in hydrogen. Needs a fine rolling mill and winding.
- Thin iron or silicon-steel tape: easiest, poorly square, lossy. Worth simulating as the pessimistic case.
- To decide: does a material we process ourselves from 1890 stock satisfy the "no exotic alloys" rule?

## 5. Clock power (easy to miss)
Magnetic logic needs a strong, regular clock supply. The 1950s machines generated it with tubes or
transistors. Candidate: an inductor alternator (toothed rotor, no rotor winding), cut with the dividing
head. Tesla built high-frequency alternators about 1890-91; plan on 5 to 10 kHz. Core-diode logic could
run two phases from one machine, clock near the supply frequency (guess). A parametron would get a
clock of only some hundreds of Hz (guess).

## 6. Memory
| Use | Candidate | Note |
|---|---|---|
| Registers | core-diode shift stages | same parts as the logic |
| Working store | coincident-current core memory | same core process; sense signal is weak with no transistors: check early |
| Fixed program | woven wire through cores (core rope / Dimond ring) | the program is wiring, laid by machine |
| Loading, copying | punched tape or cards | 1890 stock |
| Serial store | magnetostrictive delay line (steel or nickel wire) | cheap; same sense problem |
| Bulk | magnetic drum | lathe-made; same sense problem |

## 7. Architecture
- Existing netlists in isa/: Hack-vN CPU 705 NAND + 52 DFF, ACC8 1203 NAND + 62 DFF (parallel, 8 bit).
- A bit-serial CPU cuts gates a lot (guess: 300 to 600 gate functions) and suits shift-register stages.
- Pulse counting: two or three hardware counters switched to the moving axes, not software polling.
- Relays at the edges: motor contactors and interlocks.

## 8. Verification ladder
1. Device models: core hysteresis with switching time, diode curve with capacitance and leakage,
   anchored on published data, then degraded for 1890 process control.
2. One gate, then a ring and a worst-case fan-out, in a circuit simulator (ngspice or own C).
   Monte Carlo over tolerances, temperature and supply amplitude. Output: design rules.
3. Gate-level simulator of the multi-phase logic obeying those rules; lockstep against a behavioural
   model, as isa/ already does; fault injection and mutation checks.
4. Control programs run against models of the lathe and arm (counting, touch search, watchdogs).
Limit: simulation cannot show that a core or diode can be made. A bench sample would.

## 9. Suggested baseline
Core-diode logic, copper oxide diodes, Mg-Mn ferrite cores, alternator clock, bit-serial CPU,
core memory plus woven program store plus tape, relays for power. Parametron kept as the backup if
diodes fail; it still depends on the core material.

## 10. First steps proposed
1. Simulate one core-diode stage and find how bad the diodes and cores may be before it stops working.
2. Same for the memory sense signal.
3. Only then choose the family and design the CPU.
