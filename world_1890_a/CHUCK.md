# Chuck jaw grip surfaces and bore-in-place (2026-12-15, README step 79)

Hand design. Nothing drawn except the plan note; jaw geometry (`chuck_jaw`) is unchanged. The chuck is three jaws on a cam ring driven by a worm (README step 3 and following); jaw pin radius R_p runs 26 to 50: the inner step face is at radius R_p - 20 (diameters 12 to 60), the outer step face at R_p + 2 (diameters 56 to 104). The outer step is 26 high (z -68..-42 in the lathe frame) and 28 wide. The assumed clamp force of **1 kN per jaw** is ASSUMED; the real one is not in the record (the key torque of ARM.md section 18, 3 N.m, is itself a guess).

## 1. Two grip surfaces, decided

| Work | Face | Why |
|---|---|---|
| Bar stock d56 to d104 held in a cradle (the arm loads it) | the drawn flat outer step face, left as milled | line contact along the 26 mm height on any diameter; no tooling per size |
| The disc spigot d80 (`disc_blank`) | the same face **bored in place to a d80 seat** (radius 40.0, arc of 28.2 mm) | surface contact: three arcs share the load and the disc runs true |

Hand checks at 1 kN per jaw:
- Bored seat: contact area 26 x 28.2 = 733 mm2 per jaw, 1.4 MPa.
- Flat face on a d95 bar (line contact 26 mm, 38 N/mm): Hertz half-width 0.14 mm, peak pressure about 170 MPa, below the yield of mild steel (the bar is left with a faint mark, which is acceptable for blanks).
- Jaw bending at the step: 1 kN acting 13 mm above the jaw's inner step, 28 mm wide: about 20 MPa at the root of a 22 mm deep step. Fine.
- The pin hole (d10) and the nose are unchanged from step 3.

## 2. Bore-in-place procedure (for the d80 seat; repeat when a worn or new jaw set is fitted)

Soft jaws: the jaws are plain mild steel as drawn (no case hardening), so the boring tool cuts them.

1. Park the saddle at zc -158 to -159 and use the **boring station (3)** with a boring bar of 12 mm shank (the chuck station of README step 11: the tool reaches the jaw faces with the turret overhang).
2. Seat a **setting ring** (ground mild steel, od 80.00, id 50, 12 thick, one per size class) against the chuck body face, and close the chuck on it with the arm's key turner. The turner's slip clutch fixes the torque, so the cam ring takes up the same elastic deflection as in use. Count the key turns (pulses from the key module) at the stall.
3. Open the chuck, remove the ring, close the chuck again to the **same pulse count** (the worm is not reversed beyond the backlash, so the cam ring returns within about 0.01 mm at the jaw), without torque limit beyond that count.
4. Bore the three outer step faces to d80.04 over the whole 26 mm height, in three passes (0.8 mm first, then 0.8, then a 0.1 spring cut and a 0.04 finishing cut; sagitta of the flat on r40 over a 28 mm face is 2.53 mm, so the bore takes metal only at the jaw edges and nothing at the centre line).
5. The spigot of every disc is turned to d79.98 +0, -0.02 (`disc_blank` spec, step 76) so it enters with 0.03 to 0.07 clearance and the jaws close it with 0.01 to 0.03 mm of jaw travel.

Error budget: concentricity of the seat to the spindle axis is set by the boring bar (spindle runout 0.02 mm, README step 3); the seat re-closes to the setting count within about 0.01; the spigot's own concentricity to the disc od is 0.05 (spec). Expect the disc od to run true to about 0.05 mm in the chuck, not the 0.02 target of README step 3 (unlikely, as stated there).

## 3. Open

- The real clamp force and the key torque (needs the chuck's cam ring, worm and friction worked out).
- Setting rings for other diameter classes (none is needed for the bar stock; the spigot is the only bored seat).
- The jaw positions for the displayed d80 spigot: R_p = 38 (face at 40.0); the geometry run shows the jaws at the closed radius (R_p = 26 to 50 slider in `view.py --jaws`), so use `--jaws 38`.
- The key pulse count at stall is not recorded in the controller list (add it to INTERFACE.md: the controller stores the count of the grip at each use).

## 3. Clamp force from the key torque: hand check (2026-12-16, README step 87)

Replaces the assumed 1 kN per jaw. Data: key torque 3 N.m (ARM.md 18, still an assumption: the axis module's clutch sets it), single start worm of module 2 (lead 6.283, pitch diameter about 15.6, lead angle 7.3 degrees) on a 38 tooth equivalent sector of the cam ring (`cam_ring`: sector pitch circle 38 teeth), three arc slots of radius 40 whose centre is 18 off the ring axis (jaw pin radius r = 18 cos t + sqrt(1600 - 324 sin^2 t), t the ring angle).
- Virtual work: clamp force per jaw F = T_ring / (3 dr/dt), with T_ring = 3 N.m x 38 x worm efficiency. Worm efficiency 0.55 / 0.45 / 0.38 at friction 0.10 / 0.15 / 0.20 (the worm self-locks: 7.3 degrees is under the friction angle 8.5 degrees at 0.15).
- dr/dt is 17.5 mm per rad at pin radius 50 (t 47 degrees), 19 at 38 (83 degrees) and 9.6 at 26 (130 degrees).
- **Result at friction 0.15 in the worm, none in the slots:** 0.98 kN per jaw at pin radius 50, 0.91 kN at 38 and 1.8 kN at 26; at 0.10 / 0.20: 1.2 / 0.83 kN at radius 50. Friction at the pin in the slot and in the jaw guide (about 0.15) takes roughly another 25 to 35 percent: **about 0.6 to 0.9 kN per jaw for large work and the d80 spigot, up to 1.3 kN for small bar**. So 1 kN was a fair guess for the large jaw opening, slightly optimistic.
- Grip torque against slipping on the d80 spigot (3 jaws at 0.7 kN, friction 0.15 on the bored seat): about 0.15 x 2.1 kN x 0.04 m = 12.6 N.m; on a d95 bar about 15 N.m. That is the limit for the cutting torque, far less than the spindle can deliver (hand: 70 N.m at 100 rpm for 750 W): finishing cuts only, or the detent has to take the torque (it is a notch pin, not a drive: not checked). Tooth load: 385 N on a module 2 tooth, about 36 MPa Lewis: fine.
- Not done: bearing friction of the ring, the worm's thrust bearing, the real key torque, a measurement.

### Key torque accepted (2026-12-18)
Joshua accepted the 3 N.m key torque as the design value. The clamp force of section 3 therefore stands: about 0.6 to 0.9 kN per jaw at large openings (1.3 kN small bar), grip torque on the d80 spigot about 12 N.m, so disc work is finishing cuts only.


## Correction from the animation (2026-12-21, README step 118)

An exact clash test of the loaded bar against the jaws at their open and closed positions shows:
- **The free outer step of the jaw is 12 mm high (lathe z -68 to -56), not 26.** The inner step (radius R_p - 20 = 25.5 to 30) fills z -56 to -42 beside it, so a bar can only be gripped on the outer face over z -68 to -56. Section 1 above (26 mm line contact, Hertz half-width 0.14 mm, peak 170 MPa) assumed 26 mm.
- Hand rescale with 12 mm: the load per length is 83 N/mm against 38, so the peak pressure rises by about the square root of 2.2, from 170 to about **250 MPa** (estimate, not recomputed), close to the yield of mild steel. The d80 bored seat (arc width 28.2, height now 12) has 340 mm2 per jaw, not 733: 3 MPa instead of 1.4.
- The loading pose of `chuck_load.py` (work centre z -228, bar end z -43) puts the bar end 13 mm into the inner step: 3,259 mm3 overlap per jaw at the open limit. The bar end must be at z -57 or shorter (work centre z -242 for the 370 bar; the animation uses it): no overlap, 11 mm of grip.
