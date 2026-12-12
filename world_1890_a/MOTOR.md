# Shared DC motor, v1, 2026-12-11

Sized by hand formulas in `tools/motor_size.py` (run it to reproduce every figure). It is **sized, not drawn**: no part scripts or plans yet. The motor is a shared design: counted once, reported separately from the lathe. Two sizes are worked out to see whether one family covers both: the 20 W motor inside the axis module (MODULE.md) and a 750 W main drive motor (DRIVES.md: the heaviest turning cut needs 417 W, so about 1 horsepower with margin).

## 1. Choice of type, voltage and speed

- **Type:** 2-pole shunt-wound DC motor, salient field poles on a steel frame, slotted laminated armature, 12-bar commutator, carbon brushes. All of it is 1890s practice; a shunt field gives nearly constant speed, which the pulse counter of the module wants.
- **Not permanent magnet (decided, Joshua 2026-12-11: no exotic alloys unless they were stock in 1890).** The armature iron is plain iron sheet, not silicon steel (1900); its core loss at the 100 Hz of a 2-pole armature at 6000 rpm is inside the loss allowance (about 1.7 W for the module motor) but not checked.
- **Why not permanent magnet, in numbers:** a magnet field would probably cut the module motor to about the d44 x 47 I first assumed (my guess, not computed), but needs cobalt steel or Alnico (1917 and 1931): G16, path risk H.
- **Module motor at 24 V and 6000 rpm** (the scan in `motor_size.py` also tried 110 V and 3000 rpm). The copper area in the slots depends on power, flux and speed, not on voltage, so voltage changes only the wire: at 110 V the armature wire is d0.14 with 123 conductors per slot side and the field has 5,000 turns of d0.13; at 24 V it is d0.33 with 21 conductors and 1,300 turns of d0.26. The 24 V motor is far easier to wind by machine and to insulate (4 V per commutator bar pair against 18 V). 6000 rpm makes the motor 16 mm shorter than 3000 rpm (the same power needs half the torque, so a smaller armature) at the price of a 216:1 train instead of 101:1 (three planetary stages either way).
- **Main motor at 110 V and 1000 rpm.** Not at 24 V: 750 W would be 31 A.
- Two supply voltages (24 and 110 V) means a converter or a separate bus: G21, not designed (a small motor-generator set or the batteries).

## 2. Results

| | Module motor | Main motor |
|---|---|---|
| Shaft power, speed | 20.3 W, 6000 rpm | 750 W, 1000 rpm |
| Supply | 24 V | 110 V |
| Shaft torque | 32.3 mN.m | 7.16 N.m |
| Armature (stack), slots, bars | d32 x 22, 12, 12 | d140 x 40, 12, 12 |
| Air gap (radial) | 0.35 mm | 0.8 mm |
| Flux per pole | 387 uWb (0.5 T in the gap) | 3079 uWb |
| Armature winding | 500 conductors, d0.33 bare, 21 per slot side, 7.3 A/mm2 | 1541 conductors, d0.93, 64 per slot side, 7.5 A/mm2 |
| Armature current, resistance | 1.23 A, 2.2 ohm | 10.1 A, 2.9 ohm |
| Field | 1286 turns per pole, d0.26, 183 mA, 4.4 W | 4568 turns per pole, d0.21, 118 mA, 12.9 W |
| Field coil section (per side) | 149 mm2 = 9.5 x 15.7 | 341 mm2 = 21.1 x 16.2 |
| Frame (yoke thickness) | d73 (8.1) | d260 (35.6) |
| Length over plates and commutator | 69 mm | 172 mm |
| Input, losses, efficiency | 34 W, 14 W, 0.60 | 1120 W, 370 W, 0.67 |
| Mass | 1.27 kg | 24 kg (a lower bound) |
| Volts per commutator bar pair | 4.0 V | 18.3 V |

**Why the module motor is that size.** The field winding, not the armature, sets the frame: 0.5 T across two 0.35 mm gaps plus the iron needs about 470 ampere-turns, and copper at 3.5 A/mm2 and a 0.45 fill needs a 149 mm2 section per coil side. That makes the coil 9.5 mm high and 15.7 mm thick, hence the d73 frame, the 69 mm length and the 4.4 W of field loss (about a fifth of the output). Shrinking the gap to 0.25 mm saves 5 mm of length and cuts the field loss to 2.7 W, but the armature must then be concentric within 0.05 mm.

## 3. Part types (about 14, not drawn) and how the shop makes them

| Part type | Made by | Note |
|---|---|---|
| `mot_yoke` | steel tube or bar, faced and bored on the lathe | module OD73 ID57 x 53; main OD260 ID189 x 72 |
| `mot_pole` | milled from bar, shoe turned | two per motor, bolted through the yoke |
| `mot_plate` | turned from plate; drive-end and commutator-end variants | carries the bush; spigot fits the yoke bore |
| `mot_shaft` | turned from rod | steps for the stack, commutator and bushes |
| `mot_lam` | blanked from 0.5 mm iron sheet in a press | the only part the lathe cannot make; see below |
| `mot_clamp` | turned, two per armature | holds the stack |
| `mot_bar` | sawn from drawn copper strip, 12 per motor | mica between from stock sheet |
| `mot_hub` and V-ring | turned; insulating sleeve from stock | commutator is assembled, clamped, then turned true |
| `mot_brushbox` | drilled brass block | spring from stock |
| `mot_brush` | carbon, cut to size (stock source, G15) | |
| `mot_bobbin` | turned fibre or hard rubber | field coil former |
| `mot_liner`, `mot_term` | stock sheet, cut; terminal block | |
| `col_bush` (existing) | bronze bushes, new variants | |

Tooling: a blanking punch and die per armature size (`lam_punch`, `lam_die`, tool steel, plain discs: no slots, so no filed windows), and a winder per coil kind.

**Route, in order**
1. **Stack.** Blank the discs, coat with varnish, stack on an arbor between the clamps, bake under pressure.
2. **Armature iron.** Turn the outside diameter on the arbor; mill the 12 slots on the dividing head (this is why the discs are plain); line each slot with a paper or fibre strip.
3. **Commutator.** Build the 12 bars and mica on the hub, clamp with the V-rings, press on the shaft. Turn it true last, after winding.
4. **Armature winding.** A needle winder threads the wire through the slot mouth into each slot (500 conductors of d0.33; slot opening about 1.5 mm for the needle); the coil ends are laid to the bars. Not designed; it is the one real machine this motor needs.
5. **Field coils.** Wound on the bobbins on a lathe with a traverse (lead screw), 1286 turns of d0.26. Easy; the lathe itself is the winder.
6. **Frame.** Bore the yoke; bolt the poles in; bore the pole faces and the plate spigots in one setup so the air gap is even; line-bore the bushes with the plates on.
7. **Varnish and bake** the armature and coils (stock varnish, G7); assemble; run in with the brushes set at the neutral position; check by the module's own pulse count.

## 4. One family, two sizes

Every part type above is shared as a **variant** (diameters and lengths change; the process route does not). The punch and die set, the winder's needle and the arbor are per size. So the main motor adds no part types, only variants and its own press tools. The main motor is **about 24 kg**, which is a lower bound: 1890s motors of 1 horsepower were several times heavier, and mine has no ventilation allowance or continuous-duty margin.

## 5. Weak points

1. **Everything rests on assumed magnetics:** 0.5 T gap flux, 1.2 to 1.4 T in the iron, a 35 percent iron mmf allowance, a 0.33 slot fill for fine round wire, 7.3 to 7.5 A/mm2 hot in the armature. The real frame may be 10 mm longer or shorter.
2. **The armature current density is high** (7.3 A/mm2): fine for minutes (3.3 W in 0.13 kg of copper), not for hours. The module duty is minutes at a time.
3. **The needle winder is not designed,** nor the connection of 24 coil ends to the bars (hook and solder, or crimp); this belongs with G6 (wiring) and is probably the largest single machine the motor needs.
4. **Balance** is not designed; the d32 armature at 6000 rpm is small, the d140 one at 1000 rpm is slow, so both are probably tolerable.
5. **Lamination die life:** blanking 0.5 mm sheet in tool steel is routine, but the press and its feed are an extra machine (G13).
6. **Two voltages** (24 and 110 V): the converter is not designed (G21).
7. **The efficiency figures are estimates:** 0.60 and 0.67 assume plain bushes and carbon brushes; a lower figure raises the heat in the module (22 W at rated load now).
8. **Insulation class:** cotton and silk (limit about 90 K); varnished windings at 83 K in the module are close to the limit.
