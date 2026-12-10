# Transfer arm: requirements and first concept (v0.6, 2026-12-10, for review)

Register item G3 (TECH_GAPS.md). Sections 1 to 6 are the requirements and the choice of concept; sections 7 and later record the geometry drawn so far (dock half, turntable). Loads are first-pass hand calculations; geometry is checked in CadQuery.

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
- Dock hold-down: the pull stud must resist the overturning moment. With the three-spoke footprint (seats on a 300 mm circle, 150 mm lever to every edge) the stud tension is at most about 3.7 kN; see section 7.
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

- Only the dock half is drawn (section 7). The turntable, column, boom and wrist are not; the dock support is not designed, so the 0.55 kN.m hold-down is an assumption.
- Touch search of 12 square sockets and M16 studs is untested: stud latching needs a compliant spreader; failure to latch has no recovery path yet.
- Dropped work, a jammed cradle or a missed seat has no handling.
- Accuracy depends on slide play and backlash, not on beam stiffness.

## 7. First geometry: the dock half (2026-12-10; footprint redesigned the same day)

Three new part types, each with specification, plan and checkable plan (all verified): `arm_base`, `latch_slide`, `latch_screw`. Changed: `pull_stud` dock variant (neck 60, so the head underside is 60 above the dock plate); `dock_plate` (redesigned); `verify_plan.py` gained `KEEP` (sawing an outline). `python stations.py` checks it all on the dock.

**Footprint redesign.** The first version kept the old 360 x 280 dock plate, whose three seats left only 52 mm of lever from the stud to the nearest tipping edge, so the arm's 0.55 kN.m needed an 8 to 11 kN stud load. Joshua allowed redesign, so both halves are now three-spoke plates. The seats sit on a circle of 300 mm radius at 120 degrees (an equilateral triangle, 520 mm sides), so the stud is 150 mm from every edge in every direction. Dock plate: 60 x 30 spokes, 13.8 kg. Arm base: hub 140 x 230 x 40 plus 60 x 30 spokes, 18.3 kg (was 29.7). The pad (flat) is on the +x side, away from the lathe, so no spoke reaches the stations.

- **arm_base**: seats on the two dock cones (blind d24 holes, line contact) and the flat; stud bore d44; pocket (floor at 22) for the slide; screw bore along y through the hub end wall.
- **latch_slide**: hardened wedge, 7.8 thick at the flat, roof falls 3 degrees; keyhole slot (22 wide, d36 hole) so the head passes when the slide is 25 mm back; nut block with Tr12x3.
- **latch_screw**: Tr12x3 screw along y, collar on the pocket wall, stub for the drive.
- Checks: seating gaps 0.000 at both cones and the flat; no overlaps with the dock or with the lathe, stations and drives (dock plate now spans x 524 to 1060, z -700 to -80 in the lathe frame, station plates end at x 450); latched, half-way and open slide all clear (slide-and-screw thread overlap expected); head clears the open slide by 2.1 mm and touches the latched one.

### Loads (first pass, hand calculation; arm weight W is a guess)

With a 150 mm lever, tipping with 0.55 kN.m needs a stud tension of 3.7 kN minus the weight of the arm over the stud:

| Arm weight W | Stud tension | Latch screw force | Screw torque (mu 0.15) |
|---|---|---|---|
| 0 (worst case) | 3.7 kN | 1.3 kN | 3.3 N.m |
| 1.5 kN | 2.2 kN | 0.8 kN | 1.9 N.m |
| 2.5 kN (250 kg) | 1.2 kN | 0.4 kN | 1.0 N.m |
| 3.7 kN or more | none | none | none |

So the design case is 3.7 kN and 3.3 N.m (before: 8 to 11 kN and 7 to 9.5 N.m). Neck stress 12 MPa, M16 root 25 MPa. Spoke bending about 33 MPa (dock, with posts under the seats) and about 41 MPa (arm base) at the design case. The wedge self-locks (3 degrees against a friction angle of 8.5 degrees on each face); release needs about 0.9 kN.

### Weak points

1. **The wedge is nominal only.** The latch touches at zero gap; real preload is an interference of about 0.1 mm taken up elastically. The head bears on a crescent on one side of the keyhole, so the load is off centre. The slide also bridges over the d44 bore, and the nut block walls are only 3 mm thick.
2. **Engage thrust** (now about 1.3 kN, towards the pocket) is taken at the stub end, where a collar or pinion is not yet designed. The integral collar only resists release.
3. ~~The slide is not retained against lifting~~: fixed in section 8, the turntable deck covers the pocket with 0.2 mm clearance.
4. **The dock support is still not designed.** The dock plate needs posts under the seats; the hold-down posts are drilled but the frame is not drawn.
5. **Footprint cost.** The dock now needs a clear area of about 540 x 620 mm per machine, and the stud and seat coordinates changed, so any later station layout must respect that.
6. The latch drive (about 3.3 N.m), and sensing of latched or open, are not designed.

## 8. Turntable (2026-12-10)

Four new part types, each with specification, plan and checkable plan (verified): `turn_deck`, `turn_ring`, `turn_pin`, `turn_table`. Changed: `arm_base` (six M12 holes in the hub top), `latch_slide` (block 17.8 high so the deck clears it by 0.2 mm). `python stations.py` places them on the arm base.

- **turn_deck**: d230 x 20 disc bolted to the hub top with six M12 bolts at x +-50. It covers the slide pocket, so it also retains the slide. A groove (210/170 x 1.5) takes the bronze ring.
- **turn_ring**: phosphor bronze thrust ring, 3 thick, 1.5 proud of the groove. Wears; replaceable.
- **turn_pin**: pivot pin; d90 flange bolted to the deck (four M12), d60 journal through the table, M36 end for the preload nut. Nut and washer are standard hardware.
- **turn_table**: d230 x 30 disc (8.6 kg) riding on the ring, bore d60, counterbore over the pin flange, eight M12 holes on a 180 pcd for the lift column.
- Mass so far: arm base 18.2, deck 6.2, ring 0.3, pin 1.3, table 8.6: about 35 kg. The column, boom and lift gear are still to come; a total of about 150 kg (1.5 kN) is my guess, which gives a stud tension of about 2.2 kN.
- Checks: deck on the hub 0.0 gap; ring to table 0.0; table clear of the deck by 1.5; slide to deck 0.2; pin in the table bore 0.0 (fit); no overlaps with the dock, lathe, stations or drives.
- Loads (hand calculation): tipping about the ring edge (r 105) with 0.55 kN.m needs 5.2 kN less the weight over the pin; M36 stress about 7 MPa; the four pin flange bolts about 1.3 kN each; the six deck bolts about 3.7 kN each in the worst direction (M12 is far above this). Bronze ring pressure is a few MPa.
- **Friction to turn**: with the arm weight on the ring and mu 0.1, about 35 N.m (at 3.5 kN) and about 130 N.m if the pin is preloaded to 10 kN. Set the preload light.

### Weak points

1. **The rotation drive is not designed.** The table has no teeth or worm; a drive of 35 to 130 N.m at low speed is needed, and no angle sensing exists (position by touch).
2. **Whether the lathe can make the d230 parts is not checked.** The swing over the bed is 240, but only 120 over the cross slide, so facing and turning a d230 disc with the turret needs a check.
3. **Plain bronze on steel** with no lubrication path drawn; chips can lodge in the groove.
4. **The preload nut** has no locking drawn. The preload sets friction and uplift margin, and nothing measures it.
5. **Power and signal across the turntable** (slip rings) still not designed; the central pin is the natural axis for a ring stack.

## 9. Lift column (2026-12-10)

Seven new part types, each with specification, plan and checkable plan (all verified): `col_base`, `col_top`, `col_rod`, `col_bush`, `col_carriage`, `lift_nut`, `lift_screw`. `arm.py` places the column on the table and checks it; `stations.py` puts the whole arm stack on the dock. The arm now has 14 part types.

- **Layout.** A column bolted to the table top: base plate (220 x 220 x 25, six of the table's eight M12 holes; the other two clash with the rod sockets; a d100 hole clears the pivot pin end), two d50 ground rods 160 apart, a top plate, a Tr20x4 lift screw between the rods, and a carriage (80 x 270 x 200) on bronze bushes. The carriage hangs from a flanged nut on the screw. The boom bracket bolts on the carriage's +x face with four M12. Rods are ground stock cut to length (705), clamped in sockets by M10 set screws, so no rod needs turning.
- **Travel.** 410 mm, carriage bottom from z 55 to 465 above the table top. That covers the reach needed from the dock (bench to the steady-rest studs) if the wrist drops about 250 mm below the boom; the wrist is not yet drawn. At full lift the carriage top is 30 mm under the top plate.
- **Checks.** No overlaps at lift 0, 205 and 410; no overlaps with the rest of the dock, lathe, stations and drives. Mass of the column 59.4 kg.
- **Weight so far:** base and latch 18.8 kg, turntable 16.3 kg, column 59.4 kg: 94.5 kg (0.93 kN). Boom, wrist and drives are still to come; my guess for the whole arm is about 150 kg, which keeps the stud tension near 2.4 kN. The turning part so far is 69.5 kg. The column's centre of mass is 52 mm behind the axis (away from the boom), which cancels about 30 N.m of the boom moment when the boom points forward and adds the same when it points backward.
- **Rods (hand calculation).** With the 0.55 kN.m boom moment and 200 mm between the carriage ends, each rod takes 1.4 kN at each end of the carriage. Bending stress 19 MPa, tilt at mid stroke 0.63 mrad, which is about 0.6 mm at the tip of a 0.9 m boom.

### Weak points

1. **Boom droop** of about 0.6 mm from rod bending is small but real; add the slide play of the boom and wrist and it will grow. Touch search should absorb it.
2. **The 755 mm lift screw** needs the multi-setting plan of section 8 of the spec, like the lathe's lead screw, and has to be made before the arm is complete. A shorter stroke would shorten it.
3. **No drive, no limit switches, no home position.** The stub of the screw (d10) is meant for the shared axis module; nothing is designed. The nut carries the whole weight, so a broken nut drops the carriage; no safety nut or brake.
4. **Lubrication and wear:** bronze on ground steel with no oil path drawn.
5. **Slack in the rod sockets.** Rods are held by M10 set screws only; I have not checked the stiffness of that joint (it counts as pinned in the calculation).
6. **Carriage mass** 22.8 kg and the plates are solid; lightening is possible.
7. **Power and signal for the carriage and boom** (slip rings, then a cable chain up the column) not designed.

Next: the radial boom and the wrist on the carriage, which also fixes the final arm weight.
