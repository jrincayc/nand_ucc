# Experiment: does a square-loop core creep under repeated sub-threshold pulses?

Why: ../RAM_LSM.md says the word-organised memory only works if the 255 other words of a bit plane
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
| 1 to 10 % | lower the information current (../RAM_LSM.md window gets narrower), or refresh periodically |
| over 10 % | the word-organised memory with square-loop cores of this kind is not usable at k = 2; try the book's k = 1.6 or a lower r |

Whatever comes out, the number to record is the r at which the loss after 10^5 pulses first
exceeds 1 %: call it r_max. Divide the design information current by F0: that must stay below r_max
with margin for the +-11 % drive and +-5 % F0 spreads (../RAM_LSM.md, book formulas in section 24.2).

## Pitfalls

* The core remembers its history: start every run from a freshly reset core and note room temperature.
* Eddy currents and the resistance of the pulse circuit can make a slow rise look like a lower threshold.
  Check with the 5 us pulse.
* Count pulses with the microcontroller, not by hand. Log everything to the serial port.
* A salvaged core with unknown alloy: record what you can (size, tape or ferrite, colour, markings).

## Parts that can be bought new (searched 2026-12-27; stock and prices not verified at purchase time)

* **Cores (best new option): Metglas 2714A "Magamp" square-loop toroids**, sold by Proterial (Hitachi Metals) through Mouser, part numbers MP1005..., MP1303..., MP1506..., up to MP3506... (outside diameter 9.6 to 34.1 mm). Datasheet: 2714A cobalt-based amorphous ribbon 18 um thick, saturation 0.57 T, squareness over 95 %, powder-coated case. Mouser listed some at about 2 to 12 dollars each. Take the smallest outside diameters (MP1005, MP1303 families), two or three of each, because small cores are easier to wind with 20 turns. The datasheet gives no coercive force and no per-part dimensions: read them on the Mouser part page before buying and calculate the threshold F0 = Hc x mean path length at step 1.
* **Not the same material as the design.** The book's cores are 1/4 mil Mo-permalloy tape; these are 18 um cobalt amorphous. Both are square-loop metal tape, so this tests whether metal tape cores creep under repeated sub-threshold pulses and how the loss scales with r, but the numbers for the real cores must be measured on tape cores of the real alloy. Also different: thicker ribbon (slower flux reversal, longer pulses needed; the 20 us pulses are fine).
* **Closer material, harder to buy:** Magnetics Inc. (Pittsburgh) makes Square Permalloy 80 and Square Orthonol tape-wound toroids (the alloys the book's era used). I found datasheets but no stock listings: it is request-for-quote, probably with a minimum order. Worth one email for a sample of the smallest sizes.
* **Another new source:** Toshiba/Dexter MT and MS series cobalt-amorphous saturable cores (Br/Bm 94 % or more for the MT series; sizes from 7 x 4 x 3 mm up). I did not verify that a distributor stocks them today.
* **Ferrite core memory cores are not sold new.** Only surplus or used planes (eBay, surplus dealers) exist; the doc's second-best option stays surplus.
* **Electronics, all ordinary stock:** a Raspberry Pi Pico (12-bit ADC, 133 MHz, counts pulses and logs to USB serial; better than an Arduino Uno, whose 10-bit ADC is marginal for a 1 % loss) or an Arduino with an ADS1115 16-bit ADC; a logic-level MOSFET (IRLZ44N or similar) as the pulse switch, a second small MOSFET to discharge the integrator capacitor; 1 ohm sense resistor; 1N5819 flyback diodes; 10 kohm and 0.1 uF film capacitor for the integrator; 0.2 to 0.3 mm enamelled wire; a bench supply with current limit (5 to 12 V). No exotic parts.

### Real numbers from the Metglas datasheet (magamp_opt, tables on pages 4 and 5) and the Mouser list (2026-12-28)

Candidate cores in stock at Mouser (price, stock; ID x OD x height in mm; Lm mean path, Ac core area, from the datasheet):

| Part | Price | Stock | ID x OD x H | Lm cm | Ac cm2 | Full flux 2 Bsat Ac | Notes |
|---|---|---|---|---|---|---|---|
| MP1505M4AS (powder coated) | 7.50 | 314 | 8.76 x 16.87 x 6.29 | 3.87 | 0.11 | 12.5 uWb | **first choice**: roomy window (0.60 cm2), middle area |
| MP1303P4AS (boxed) | 3.20 | 123 | 7.6 x 15.0 x 5.4 | 3.50 | 0.04 | 4.6 uWb | cheapest; small signal |
| MP1506P4AS (boxed) | 7.41 | 182 | 7.5 x 17.4 x 8.6 | 3.86 | 0.14 | 16 uWb | biggest signal of the small ones |
| MP1205P4AS (boxed) | 5.06 | 409 | 6.5 x 14.1 x 6.9 | 3.14 | 0.06 | 6.8 uWb | |

Buy about 4 of MP1505M4AS and 2 of MP1303P4AS (about 43 dollars): the second size shows whether the result depends on the core size.

What the datasheet says that matters here:

* **Coercive force depends strongly on speed** (page 3): about 0.24 A/m static, 3 A/m at about 4 kHz, 5 A/m at 10 kHz, 22 A/m at 100 kHz. For pulses of 5 to 100 us, estimate Hc about 3 to 15 A/m, so the threshold F0 = Hc x Lm is about 0.1 to 0.6 At for these cores (MP1505M4AS: about 0.12 At at 100 us, 0.4 At at 20 us). Measure it in step 1; the rate dependence is itself a creep-like effect (the book's design uses the threshold at 14 us).
* **Squareness is lower than the >95 % on the first page**: the test specification at 5 kHz is a minimum of 84 % (powder coated), 86 % (boxed AS) and 92 % (boxed AH variants, which exist, e.g. MP1506P4AH, but were not in your list). The design cores are assumed squarer. A creep result from an 84 % core is a pessimistic bound; buy an AH part if one is in stock.
* **Flux is large**: 4.6 to 16 uWb against 0.32 uWb (logic core) and 1 uWb (RAM select core) in the simulation. This changes the drive, not the ratios r = I/F0 being tested.

Drive and read-out for these cores (this replaces the 20-turn figure above):

* **Volt-seconds set the pulse length.** A full flip needs N x Phi = V x t across the winding. MP1505M4AS: 12.5 uWb per turn, so a 10-turn set/reset winding needs 125 uV-s: 25 us at 5 V, 14 us at 9 V. Use **10 turns** and make the full set and reset pulses **100 us** (the sub-threshold creep pulses do not flip the core, so their length is free). With 20 turns the full flip would need 50 us at 5 V; 10 turns is easier.
* **Current:** threshold 0.1 to 0.4 At is 10 to 40 mA with 10 turns; a full-reset pulse at 5 to 10 x F0 is 0.1 to 0.4 A for 100 us. A 7805 and a 220 to 470 uF capacitor are enough; for the biggest pulses the raw 9 V through a 10 ohm resistor is also fine.
* **Integrator:** sense winding 20 turns gives Vc = N Phi / RC = 0.25 V for a full flip with 10 kohm and 0.1 uF (RC = 1 ms), too small for a 12-bit ADC to resolve 1 % (about 3 counts). Use 4.7 kohm and 0.1 uF (about 0.5 V) and an ADS1115 (16 bit), or oversample the Pico ADC 16 times. Calibrate with the same pulse widths every time.
