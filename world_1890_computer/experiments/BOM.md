# Bill of materials for the experiments

Machine-readable copy: `bom.csv`. Prices appear only where I have a source (the Mouser list in `data/mouser_metglas_cores_2026-12-27.csv`, a snapshot of 2026-12-27 that was not re-checked); everything else is ordinary stock and I have not priced it. Quantities include spares. Safety: `SAFETY.md`.

## A. Copper oxide discs (EXPERIMENT_COPPER_OXIDE.md)
| Item | Qty | Spec / note |
|---|---|---|
| Copper washers or discs | 6 | pure copper (not brass or plated), about 15 to 25 mm; the experiment needs 4 |
| Propane torch and cylinder | 1 | used outdoors or at an open window |
| Fire surface | 1 | firebrick, steel plate or concrete slab |
| Tongs, leather gloves, safety glasses | 1 set | hot copper does not glow below about 500 C |
| Water bucket (quench) | 1 | the quench water is waste, see SAFETY.md |
| Vinegar and salt | small | cleaning only |
| Wet-and-dry sandpaper, 400 to 1000 grit | 4 sheets | wet sanding only; the dust is the hazard |
| Respirator (P100 or at least N95), nitrile gloves, splash goggles | 1 set | for sanding Cu2O |
| Closed, labelled waste container | 1 | hazardous-waste collection, never the drain |
| Contact materials | a few | tin foil, graphite (pencil lead), brass screw; **no lead, no galena** |
| Clamp or clothes peg and a small weight | 1 | consistent contact pressure |
| 5 V supply (bench or USB) | 1 | |
| Resistors, 0.5 W | 2 each | 47, 150, 470, 1.5k, 4.7k ohm (forward steps), 1k and 100k ohm (reverse) |
| Multimeters | 2 | one for current, one for voltage; or one meter and patience |
| Clip leads | 8 | separate current and voltage clips |
| Optional: Pi Pico or Arduino and breadboard | 1 | disc capacitance, step 4 |

## B. Core creep rig (EXPERIMENT_CORE_CREEP.md)
| Item | Qty | Spec / note | Price (Mouser snapshot) |
|---|---|---|---|
| Metglas MP1505M4AS square-loop toroid | 4 | 8.76 x 16.87 x 6.29 mm, 12.5 uWb full flux; first choice | 7.50 each, 314 in stock |
| Metglas MP1303P4AS toroid | 2 | 7.6 x 15.0 x 5.4 mm, 4.6 uWb; also the demo core | 3.20 each, 123 in stock |
| Enamelled copper wire, 0.25 mm | 1 spool, 20 m | set/reset 10 turns, sense 20 turns, bias optional | |
| Raspberry Pi Pico (or Arduino plus ADS1115 16-bit ADC) | 1 | counts pulses, logs to USB serial | |
| ADS1115 breakout | 1 | 16-bit read of the integrator | |
| Logic-level N-MOSFET (IRLZ44N or similar) | 3 | pulse switch, integrator discharge, spare | |
| Flyback diodes 1N5819 | 6 | across every pulsed winding | |
| Sense resistor 1 ohm, 1 W | 2 | current in the source lead | |
| Resistors 4.7k, 10k, 10 ohm | 5 each | integrator (4.7k with 0.1 uF), gate resistors, current set | |
| Capacitors 0.1 uF film, 220 to 470 uF electrolytic | 3 + 2 | integrator; supply reservoir | |
| 7805 regulator, 9 V battery and clip (or a 9 V supply) | 1 | about 40 mA total | |
| Fuse 500 mA fast, holder | 2 | on the supply | |
| Breadboard, hookup wire, multimeter | 1 set | oscilloscope optional but useful for the pulse shape | |

Cost of the cores: 4 x 7.50 + 2 x 3.20 = 36.40 USD (snapshot). The datasheet (Proterial magamp_opt.pdf) is not copied here.

## C. Demo rungs 0 to 2 (EXPERIMENT_DEMO_RUNGS.md): one build of each, 23 cores
Design: turns 10 / 12 / 2 / 3 (clock / output / data input / inhibit), write winding 10 turns; see DEMO.md and `../sim/rung2_results.txt`.
| Item | Qty | Spec / note | Price |
|---|---|---|---|
| Metglas MP1303P4AS toroid | 30 | 23 cores plus spares; the simulation used its 4.6 uWb | 3.20 each (96.00 total), 123 in stock |
| Enamelled copper wire, 0.25 mm (30 AWG) | 1 spool, 30 m | the three rungs use 1.6 + 1.2 + 2.5 = 5.3 m of turns plus leads | |
| Silicon switching diodes 1N4148 | 150 | 120 used: **5 in series per loop** (24 loops incl. taps; the register bit needs 5, see `../sim/rung1_silicon_scan.txt`); spares let you try 4 and 6 | |
| Series resistor 2.7 ohm, 0.5 W | 25 | one per logic loop (20 used) | |
| Series inductor 68 uH, at least 0.5 A | 20 | one per logic loop (20 used); right if the core threshold is near the model's 0.21 At | |
| Series inductor 33 uH and 47 uH, at least 1 A | 20 each | spares: the retune scan (`../sim/rung2_retune_scan*.txt`) shows 30 to 40 uH is needed once the threshold is 2x or more | |
| Write resistor 22 ohm, 0.5 W | 12 | one per input or ONE core (10 used) | |
| Probe resistor 47 ohm | 5 | one per output tap (4 used); **not 4.7 ohm**: a low-resistance tap on the recirculating Q core steals its signal (rung 1 fails). Peak about 12 V on a ONE, use a x10 scope probe | |
| Logic-level N-MOSFET (BS170 or 2N7000) | 12 | write gate Q, 10 used; body diode must oppose the write-current direction | |
| Gate pulldown resistor 100k | 12 | | |
| Switches | 5 SPST + 2 DPST | rung 0: 3 SPST, rung 1: 2 SPST, rung 2: 2 DPST (the rungs can share) | |
| Clock driver, per channel (2 channels) | 2 | **switch plus series resistor, no regulator** (simulated, `../sim/clockdrv_scan.txt`, `rung2_rser_scan.txt`): 200 V N-MOSFET (IRF640 class), gate hard on for 9 to 12 us, series resistor from the +100 V rail: 150 ohm for a core threshold near 2x the model, 150 ohm at 60 V for 1x (0.4 A), 75 ohm for 3x (each 5 W metal-oxide or three 2 W in parallel; keep a set of 56, 75, 100, 150, 180 ohm to choose from), 10 uH choke at least 2 A in the string (the string must total about 10 uH), UF4007 flyback diode drain to rail | |
| Gate driver (TC4420 or MCP1407) | 2 | 10 V gate drive from the Pico's 3.3 V; 0.1 uF and 10 uF 160 V capacitors at the rail | |
| Write-gate pulse (WRG) | 1 | 5 V logic pulse, 14 us, timed as phase B, from the Pico | |
| Flyback diodes (UF4007) | 6 | one across each clock string | |
| Raspberry Pi Pico | 1 | timing: phase A, phase B, WRG | |
| Supplies | 3 | +100 V (bench supply or boost converter, current limited 0.5 A, pulse reservoir 10 uF or more), +9 V, +5 V; fuses as in SAFETY.md | |
| Oscilloscope, 2 channels, 20 MHz or better | 1 | to read the probe voltages; a multimeter cannot | |
| Multimeter, breadboard or perfboard, hookup wire | 1 set | | |

Window check (computed, not simulated): the busiest core carries about 32 turns of 0.25 mm wire in a 45 mm2 window, well under 10 percent fill.

## Totals of purchases that have a price source
Cores for B and C together, if bought separately: 36.40 + 96.00 = 132.40 USD (snapshot of 2026-12-27; 4 x MP1505M4AS and 2 + 30 x MP1303P4AS). The 32 MP1303P4AS cores are within the 123 in stock.
