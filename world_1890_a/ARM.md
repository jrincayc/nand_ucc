# Transfer arm: requirements and first concept (v0.1, 2026-12-10, for review)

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

## 5. Open questions (decisions wanted)

1. Is cylindrical acceptable as the concept to design first?
2. Should the arm be one design for all machines, or one per machine group? One shared design is cheaper in part types and fits "cars carry the arm".
3. Does the arm ride on a car (docks at each machine) or stay at the lathe? The dock decision assumed it docks.
4. The arm's own controller, power, and wiring (slip rings or a trailing cable on the turntable) are not designed.

## 6. Weak points

- Nothing is drawn or checked. The dock support is not designed, so the 0.55 kN.m hold-down is an assumption.
- Touch search of 12 square sockets and M16 studs is untested: stud latching needs a compliant spreader; failure to latch has no recovery path yet.
- Dropped work, a jammed cradle or a missed seat has no handling.
- Accuracy depends on slide play and backlash, not on beam stiffness.
