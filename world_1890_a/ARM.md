# Transfer arm: requirements and first concept (v0.3, 2026-12-10, for review)

Register item G3 (TECH_GAPS.md). Nothing here is drawn yet; this is the requirements list and a choice of concept. Numbers are first-pass hand calculations, not checked in CadQuery.

## 1. What the lathe asks of the arm

| Task | Where | Needs |
|---|---|---|
| Pick a cradle from a station, carry it | stations at x350, z-200 and z-590, bench y-240 | seat on two cones plus flat, capture 6.5 mm; payload to 50 kg |
| Load and unload the chuck | jaw faces near z0, axis y0 | work held by the cradle vees, turned end for end; self-centring jaws absorb a few mm |
| Place work between centres | head centre z-29, tail point to z-480 | find the centre by touch search; quill advances |
| Move tailstock and steady rest | lift studs on the tail base (x-62, x48) and steady frame (x±75, y125) | spreader beam latching two M16 studs; 12.3 kg and 9.4 kg |
| Clamp them | bolts at x±79 (tailstock), x±125 (steady) | torque nut driver, 10 N.m, 12 square, search for the head |
| Turn the key of the chuck | worm drive key | rotary drive with torque limit |
| Keep the arm docked | dock at x720, z-390, bench y-240 | two cones, flat, central pull stud; capture 10 mm |

## 2. Reach from the dock

| Target | Distance from dock, mm |
|---|---|
| stations in / out | 416 / 421 |
| steady stud (about z-300) | 651 |
| far tailstock bolts (z-755) | 738 |
| head centre | 805 |
| near tailstock bolts (z-520) | 810 |
| chuck jaws | 819 |
| far bed end | 877 |

So the arm needs a horizontal reach of about 0.4 to 0.9 m and a vertical range from bench (y-240) to about y+170 (steady stud tops), plus clearance when carrying a standing 230 disc: about 500 mm of lift.

## 3. Concepts

| Option | Axes | For | Against |
|---|---|---|---|
| A. Cylindrical | turntable, lift, radial boom, wrist roll | simplest to build from lathe parts; shared axis module drives each; reaches the stations, lathe and cars by swinging | boom is a long cantilever; turntable bearing takes about 0.55 kN.m |
| B. Cartesian gantry | three linear axes over the lathe | stiff, easy to calibrate | gantry spans the lathe and cars; needs its own foundation; cannot also serve other machines |
| C. Articulated (SCARA or jointed) | rotary joints | reaches around obstacles | accuracy depends on angle encoders, which the world lacks; poor fit with touch calibration |

**First choice: A, cylindrical.** It fits the dock (one pull stud and two cones define the turntable axis), it reaches both stations and the lathe by turning, and its axes are lead-screw stages, which the lineage can make.

## 4. First-pass numbers for A

- Moment at the dock with 50 kg at 0.9 m: about 440 N.m for the load plus about 110 N.m for a 25 kg boom, about 0.55 kN.m.
- Boom of 120 x 120 x 8 box section (steel plate): tip deflection about 0.08 mm under 50 kg and about 0.015 mm under its own weight, at 0.9 m. Bending is not the problem; slide play and the turntable bearing will be.
- Dock hold-down: the pull stud must resist the overturning moment. At a footprint of 0.4 m, edge force is about 1.4 kN plus the weight of the arm; stud and cones need checking for that.
- Positioning accuracy needed: cones and chuck jaws tolerate several mm; centres and bolts need touch search to about 1 mm; nothing needs 0.1 mm absolute.

## 5. Decisions and remaining questions

Decided (Joshua, 2026-12-10):
1. Cylindrical concept is accepted.
2. One arm design, parameterised for different sizes if needed, unless that proves a problem.
3. The arm rides on a rail car and docks at each machine. This is also how the first lathe gets assembled.
4. Insulated wire is a stock item (not constructed).

Consequences and open points:
- **Car-borne arm.** The car carries the turntable, so the overturning moment (about 0.55 kN.m with 50 kg at 0.9 m) goes through the car and its wheels while moving. Rule: boom retracted and low while travelling; the load is carried only with the boom stowed; the full-reach moment is taken only when docked, with the pull stud holding down. The stability of the car on its track under a stowed 50 kg load is not checked.
- **First assembly.** The arm that assembles the first lathe cannot have been made by that lathe, so the first arm belongs to the seed. Copies are lathe-made.
- **Power and signal across the turntable (open).** Joshua doubts a trailing cable will survive repeated flexing. Flexible stranded cord and crane festoon cable existed in the 1890s, but life over many cycles is unproven here. Options: (a) slip rings for power, with signals sent as a high-frequency carrier over the same rings (the rail-car scheme again, so one design for both); (b) limit the turntable to about +-180 degrees and use a twisting cord, a consumable. First choice is (a): collector rings with carbon brushes were standard on 1890s generators. Low-level signals through plain contacts would be noisy, hence the carrier.
- **Controller of the arm.** Not designed; it depends on the controller decision (G1).

## 6. Weak points

- Nothing is drawn or checked. The dock support is not designed, so the 0.55 kN.m hold-down is an assumption.
- Touch search of 12 square sockets and M16 studs is untested: stud latching needs a compliant spreader; failure to latch has no recovery path yet.
- Dropped work, a jammed cradle or a missed seat has no handling.
- Accuracy depends on slide play and backlash, not on beam stiffness.

## 7. First geometry: the dock half (2026-12-10)

Three new part types, each with specification, plan and checkable plan (verified): `arm_base`, `latch_slide`, `latch_screw`. Changed: `pull_stud` dock variant (neck 60, so the head underside is 60 above the dock plate). `python stations.py` checks them on the dock.

- **arm_base**: 360 x 280 x 40 plate, 29.7 kg. Underside seats on the two dock cones (blind d24 holes, line contact) and the flat. Stud bore d44. A 63 x 170 pocket in the top, floor at 22, holds the slide; the screw bore runs along y through the end wall.
- **latch_slide**: hardened wedge, 7.8 thick at the flat, roof falls 3 degrees; keyhole slot (22 wide, d36 hole) so the stud head passes when the slide is 25 mm back; nut block with Tr12x3.
- **latch_screw**: Tr12x3 screw along y, collar on the pocket wall, stub for the drive.
- Checks: seating gaps 0.000 at both cones and the flat; no overlaps with the dock for the slide latched, open and half way (thread overlap of slide and screw is expected); stud head clears the open slide by 2.1 mm and touches the latched slide.

### Loads (first pass, hand calculation, arm weight is a guess)

The three seats form a triangle with the stud near its middle. Distance from the stud to the two long edges is only 51.6 mm (150 mm to the short edge). Tipping over a long edge with 0.55 kN.m (50 kg at 0.9 m plus boom) needs, with the arm weight W acting over the stud:

| Arm weight W | Stud tension | Screw force to latch | Screw torque (mu 0.15) |
|---|---|---|---|
| 0 | 10.7 kN | 3.9 kN | 9.5 N.m |
| 2.5 kN (250 kg, guess) | 8.2 kN | 3.0 kN | 7.3 N.m |
| 4.0 kN (400 kg, guess) | 6.7 kN | 2.4 kN | 5.9 N.m |

Neck stress about 26 MPa, M16 spigot root about 57 MPa, head bearing about 58 MPa at 2.5 kN weight. The wedge self-locks (3 degrees against a friction angle of 8.5 degrees on each face); release needs about 2 kN.

### Findings and weak points

1. **The dock footprint is the real limit.** A lever of 52 mm turns 0.55 kN.m into an 8 to 11 kN stud load. It works on paper but leaves little margin. Better: move the stud or add hold-down points, or take the load on a wider footprint (outriggers or a larger dock). This changes the dock plate and the station layout, so it needs a decision.
2. **Dock plate bending.** 8 kN at the centre of a 15 mm plate held at four posts bends it about 0.2 mm and 70 MPa (rough). The dock support is still not designed.
3. **The wedge is nominal only.** The latch touches at zero gap; real preload is an interference of about 0.1 mm taken up elastically. The head bears on a crescent on one side of the keyhole, so the load is off centre. The slide also bridges over the d44 bore, and the nut block walls are only 3 mm thick.
4. **Screw thrust on engaging** (3 kN, towards the pocket) is taken at the stub end, where a collar or pinion is not yet designed. The integral collar only resists release.
5. **The slide is not retained** against lifting when the arm is off the dock. No cover is drawn.
6. **Weight.** The base is 29.7 kg before lightening.
7. Drive of the latch screw (about 7 N.m) and the sensing of latched or open: not designed.

Next: the turntable ring and column on this base, which also fixes the arm weight.
