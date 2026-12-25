# Experiment: does a square-loop core creep under repeated sub-threshold pulses?

Why: RAM_LSM.md says the word-organised memory only works if the 255 other words of a bit plane
can take an information pulse of 0.33 to 0.7 of the core's threshold (0.41 to 0.46 in the better designs, 0.71 in the first) on every write without losing
stored flux. The simulator has a sharp threshold and no creep, so it cannot answer this. Real
cores lose a little flux per pulse that grows with the pulse size, and the book's limit
(Fig. 24.3, k = 1.6) leans on exactly this. This is the measurement that matters most for the RAM.

## Safety and setup
See SAFETY.md (surplus cores and potted parts, supplies, stored energy). Put a flyback diode across every winding that is pulsed,
fuse the supply, and do not open old oil-filled or potted parts. Wiring figure: figures/core_creep_setup.svg.

## What you need

* Cores: the best match is a **wound tape core** of a square-loop alloy (Permalloy, Supermalloy,
  Orthonol, or an amorphous/Metglas toroid from a magnetic-amplifier or switching-supply choke).
  Next best: **ferrite cores from surplus core memory** (not the same material, but they show
  whether creep exists and how it scales). A plain ferrite or iron-powder choke core is a poor
  stand-in because its loop is not square; check the loop first (step 1).
* Wire: enamelled, 3 windings: set/reset winding (10 to 20 turns), sense winding (20 turns), and optionally a bias winding.
* A pulse source: Arduino (or any microcontroller) switching a logic-level MOSFET into the
  set winding through a series resistor, with a 5 to 12 V supply. A 1 ohm sense resistor
  in the source lead measures the current.
* Sensing: sense winding -> 10 kohm -> 0.1 uF capacitor (an RC integrator, so the capacitor
  voltage is proportional to the flux switched), read by the Arduino ADC after each pulse, then
  discharge the capacitor through a second MOSFET or pin. If the core is slow (ferrite
  memory cores switch in about 1 us), a pulse of 10 to 100 us still integrates fine.
* Multimeter for the resistances.

## Step 1: the loop and the threshold

1. Reset the core with a strong pulse (current well above what you expect to switch it).
2. Apply a set pulse of current I, 20 us long. Read the integrator. That is the flux switched.
3. Repeat from reset for I from low to high. Plot switched flux against I (current x turns = At).
   The knee is the threshold F0. The shape tells you squareness: a square core switches
   almost all of its flux within a few percent of F0.
4. Repeat with 5 us and 100 us pulses. A threshold that falls with longer pulses is itself creep.
   Write down the full switched flux Phi_s (integrator value at full switch).

## Step 2: the creep measurement

For each disturb level r (fraction of F0): r = 0.4, 0.5, 0.6, 0.7, 0.8, 0.9.

1. Set the core to ONE (full set pulse). 
2. Apply N pulses of amplitude r x F0 in the **reset** direction (each 20 us, 10 % duty).
   N = 1, 10, 100, 1000, 10,000, 100,000 (cumulative, one run per level; read after each decade).
3. After each decade read the remaining flux: apply a full reset pulse and integrate. Compare
   with the full switched flux Phi_s. Loss = 1 - read / Phi_s. Then set to ONE again and carry on.
   Do not read between decades if reading itself disturbs; use separate cores or repeats.
4. Repeat from the ZERO state with set-direction disturb pulses. The two directions often differ.

Also try two pulse shapes: the plain rectangle, and one with a 1 us ramp, since the memory's
drivers have edges.

## What the result decides

The memory sees about 10^4 to 10^6 writes per run (more for a long replication). Each write puts
one disturb pulse on 255 other words of every bit plane.

| loss after 10^6 pulses at r = 0.45 (the retuned designs; 0.7 for the first) | meaning |
|---|---|
| under 1 % | the LSM design point stands |
| 1 to 10 % | lower the information current (RAM_LSM.md window gets narrower), or refresh periodically |
| over 10 % | the word-organised memory with square-loop cores of this kind is not usable at k = 2; try the book's k = 1.6 or a lower r |

Whatever comes out, the number to record is the r at which the loss after 10^5 pulses first
exceeds 1 %: call it r_max. Divide the design information current by F0: that must stay below r_max
with margin for the +-11 % drive and +-5 % F0 spreads (RAM_LSM.md, book formulas in section 24.2).

## Pitfalls

* The core remembers its history: start every run from a freshly reset core and note room temperature.
* Eddy currents and the resistance of the pulse circuit can make a slow rise look like a lower threshold.
  Check with the 5 us pulse.
* Count pulses with the microcontroller, not by hand. Log everything to the serial port.
* A salvaged core with unknown alloy: record what you can (size, tape or ferrite, colour, markings).
