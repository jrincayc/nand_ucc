# Experiment: homemade copper oxide diode discs

Purpose: find out whether a copper washer oxidised with simple heat gives a usable
rectifier, and measure the few numbers that the simulation (`../sim/`, ../MODEL.md,
../GATES.md) depends on. Precision is not needed for a first pass: factor-of-two
accuracy answers the main questions.

## What the model assumes (nominal disc, per cm2 of contact area)
| quantity | assumed value |
|---|---|
| knee voltage | about 0.43 V |
| forward slope resistance | about 1.1 ohm cm2 |
| forward drop at 0.1 A on 0.2 cm2 | about 0.7 V |
| reverse resistance | about 11,000 ohm cm2 (the gates tolerate far less; a few thousand ohms total is the book's minimum) |
| capacitance | about 0.02 uF/cm2 |
| good contact size | 0.2 cm2 (about 5 mm diameter) |

The gate designs tolerate roughly +-5% in area, knee and capacitance once sorted,
but the first question is only whether a disc is in the right region at all.

## Safety
Read SAFETY.md first (lead, hot copper, dust, hygiene, waste). Short version:
* Use a propane torch outdoors or at an open window on brick or steel, with glasses, leather gloves and tongs.
  Hot copper does not glow visibly below about 500 C, so treat it as hot until it has been in water.
* **No lead and no galena.** Use tin foil, brass or pencil graphite for the contact. If you ever do decide to use any
  lead-containing material, stop and read the lead section of SAFETY.md.
* Copper(I) oxide dust is harmful if inhaled or swallowed and causes serious eye damage (supplier SDS, rat oral LD50 928-2000 mg/kg,
  inhalation LC50 about 3 mg/L over 4 h). Wet-sand only, goggles, dust mask, nitrile gloves. Wash hands before touching food, drink or your face.
* Waste (sanding and quench water, flakes, cloths, cleaning solution) goes in a closed labelled container to hazardous-waste
  collection, never down a drain: the oxide is very toxic to aquatic life.
* Never drive a disc from an Arduino pin; use a supply with a series resistor. Keep currents at or below 0.2 A.
* Figures: figures/cuox_bench_setup.svg (layout), figures/cuox_measure_circuit.svg (measurement circuit).

## Making the discs
1. Take 4 or more plain copper washers or discs (pure copper, not brass or plated).
   Clean with vinegar, rinse well, dry. Vinegar and salt are only for cleaning.
2. Heat each as hot as you can without melting (copper melts at 1085 C; the old
   process used about 1000 C). Hold about 10 minutes in air.
3. Cool two slowly (let the flame down, leave in place) and quench two in water.
4. A black outer layer (CuO) forms. Remove it by gentle WET sanding (see Safety) or let it flake into a tray,
   exposing the red-brown layer (Cu2O). Do not sand through to bare copper.
5. Record for each disc: cooling method, oxide colour, rough thickness.

## Contacts
Press a clean flat metal contact of known area onto the red face (a 5 mm
disc of tin foil, graphite, or a brass screw tip). Clamp with consistent pressure,
for example a weight or a clothes peg. Record contact diameter and pressure.
The base copper is the other terminal.

## Measurements
Use separate clips for current and for voltage sensing, so clip resistance is not
read as diode drop.

1. **Forward curve.** Supply 5 V (or a bench supply) through a series resistor.
   Measure the voltage across the disc with a multimeter and the current from the
   voltage across the resistor. Use resistors that give about 1, 3, 10, 30, 100 mA
   (for 5 V roughly 4.7k, 1.5k, 470, 150, 47 ohm; check the resistor wattage).
   Record current and disc voltage for each.
2. **Reverse curve.** Swap the disc and repeat with a 1 kohm resistor and then
   with a larger resistor at 1 V, 3 V, 5 V. Record the current (disc voltage
   divided into it gives reverse resistance).
3. **Contact repeat.** Lift and re-clamp the contact three times; note the spread
   in forward voltage at 30 mA. This shows how much is contact, not oxide.
4. **Capacitance (optional).** Charge the disc through a known resistor from a
   reverse-biased step (about 1 V) and time the decay with the Arduino ADC; or
   use a multimeter capacitance range if it has one (it will probably read low
   and wander). A rough value to a factor of two is enough.
5. **Drift.** Re-measure the forward voltage at 30 mA after 1 hour and next day.

## What to report back
For each disc: cooling method, contact area, the forward table (current vs
voltage), reverse readings, capacitance if measured, and notes (colour, flaking,
pressure). Photos help. A spreadsheet or plain text is fine.

## How the results will be used
* Knee near 0.4 V and about 0.7 V at 0.1 A on 0.2 cm2: the model stands.
* Much higher drop (over 1.5 V at 0.1 A) or poor rectification (reverse only
  10 times forward resistance): the gate limits need redoing with the real curve,
  or a larger disc, or a different process.
* Slow vs quenched difference: tells us which heat treatment to specify, which
  also affects the information count for the process.
* Contact spread: tells us how much of the sorting problem is the contact.

Pulse behaviour (how fast a disc turns on and off) cannot be measured with this
kit; it remains an unknown in the model.
