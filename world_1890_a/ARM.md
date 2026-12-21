# Transfer arm: requirements and first concept (v1.14, 2026-12-12, for review)

Register item G3 (TECH_GAPS.md). Sections 1 to 6 are the requirements and the choice of concept; sections 7 and later record the geometry drawn so far (dock half, turntable, column, boom and wrist). Loads are first-pass hand calculations; geometry is checked in CadQuery. Rule (Joshua, 2026-12-10): World_1890-A may ignore wear, coolant, swarf and contamination, so these are not listed as weak points from section 16 on.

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
| stations in / out | 600 / 600 (moved from 416 / 421 so the boom can retract to its shortest reach; see section 10) |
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

1. ~~The rotation drive is not designed~~: drawn in section 20. Old text: the table had no teeth or worm; a drive of 35 to 130 N.m at low speed is needed, and no angle sensing exists (position by touch).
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

Next: the radial boom and the wrist on the carriage (section 10).

## 10. Radial boom and wrist (2026-12-10)

Eight new part types, each with specification, plan and checkable plan (all verified): `boom_flange`, `boom_tube`, `ram_tube`, `ram_foot`, `ram_head`, `wrist_arm`, `wrist_pin`, `wrist_head`. Three existing types gained variants rather than new scripts: `col_bush` (boom bush with a key rib, ram bush, wrist bush) and `lift_screw` (boom screw); `lift_nut` is reused for the ram. The variants are checked only through the geometry run, not through their own plans. The arm now has 22 part types (bespoke counting; standard hardware excluded). `arm.py` places everything and checks it.

- **Boom.** A fixed seamless tube (OD 170, ID 150, 500 long) brazed into a plate flange that bolts to the carriage face on 20 mm spacers. Inside it a telescoping ram: seamless tube (OD 140, ID 120, 470 long), a rear plug carrying a Tr20x4 flanged nut, a front plate on which the wrist arm bolts. A Tr20x4 screw (430 long) runs inside the ram from a journal in the boom flange; turning it moves the ram. Anti-rotation: a key rib inside the front bush runs in a slot cut on top of the ram tube. A second bush on the ram's rear end supports it inside the tube. Stroke 320.
- **Reach.** Wrist roll axis from the table axis 610 mm retracted to 930 mm extended. Design range was 600 to 920; tip is 10 mm longer than planned because the ram head is thicker than first sketched. Minimum overlap of ram in tube is 150 mm at full stroke.
- **Stations moved** from x 350 to x 720 at z +210 and -990 (600 mm from the dock, where the boom is at its shortest reach). This changes the layout of the first lathe design: station plates now span x 620 to 820 in the lathe frame, z 40 to 380 and -1160 to -820. No overlaps with the lathe or drives.
- **Wrist.** An L-shaped steel arm bolts to the ram head with four M12; the roll axis is 80 mm ahead of the head and 240 below the boom axis. A roll pin (flange, d40 journal, M30 end) runs in a bronze bush; the wrist head (d160 x 30) bolts under the pin flange and carries the tool plate (not drawn) on a 130 pcd.
- **Height range.** The underside of the wrist head is 130 mm below the table top with the carriage at the bottom and 280 mm above it at the top, so 8 mm below to 402 mm above the dock plate top. The gripper hangs under that; the gripper thickness comes out of the lower end and nothing has been checked against the bench or the steady rest studs yet.
- **Checks (arm.py).** Valid single solids; no overlaps at lift 0 and 410 with the boom retracted or fully extended, nor at lift 205 with ext 160; no overlaps with the dock, lathe, stations or drives (docked, lift 0, ext 0).
- **Mass.** Column plus boom and wrist 123.9 kg (boom side about 64.5 kg). Whole arm on the dock: base and latch 18.8, turntable 16.3, column and boom 123.9: **159 kg (1.56 kN)**.
- **Moment (full reach, boom pointing forward).** Own weight of column, boom and wrist 301 N.m, 50 kg payload at 930 mm 456 N.m: **757 N.m about the table axis**, up from the 550 N.m design value. Stud tension with the 150 mm lever: 757/0.15 - 1.56 kN = 3.5 kN, inside the earlier worst case of 3.7 kN. Latch screw about 1.3 kN, 3.2 N.m. Rod load is not recomputed; scaled from the 0.55 kN.m design it would be about 1.9 kN per rod, bending about 26 MPa and tip droop about 0.9 mm (estimate, not calculated).

### Weak points

1. **Tip stiffness not calculated.** Boom tube deflection at 930 mm (tube bending plus bush clearance), screw wind-up and rod bending are all estimates; the tip droop is likely to be 1 mm or more. Touch search is meant to absorb it, but it has not been shown.
2. **The ram has bushes only at its two ends** (bronze, 0.5 mm clearance assumed). The key rib and slot carry the roll torque; no calculation yet.
3. **The 430 mm boom screw** has a thread length of 384 mm and a collar; its drive (shared axis module) and thrust bearing are not designed; the flange hole takes a journal only.
4. **Brazed joints** (tube into the flange counterbore, plugs into the tubes) need a fit and a furnace or torch process; neither is planned yet.
5. **Station relocation** is my change, not yet confirmed by Joshua. If it is not wanted, the boom needs another way to retract further or the column must move.
6. **The wrist roll drive, roll limits and the tool plate (gripper, spreader beam, nut driver)** are not designed.
7. **Height margin at both ends of the lift** is tight (see above).
8. No power or signal path to the wrist; no limit switches on the boom.

## 11. Cradle gripper (2026-12-09)

Decisions (Joshua, 2026-12-09): the wrist takes its tools through a **tool changer** (one latch coupling on the wrist, tools waiting in stands), and cradles are lifted by **hook jaws on their edges** (no change to the cradle). This step draws the gripper only; the coupling, stands, spreader beam, nut driver and key turner are still to come. Three new part types, each with specification, plan and checkable plan (verified): `grip_body`, `grip_screw`, `grip_jaw` (variants bar and disc). `cadquery/gripper.py` places the gripper on a cradle and checks it.

- **Principle.** A body with a channel open at the bottom carries a two-hand Tr20x4 screw (right-hand thread one side, left-hand the other). Each jaw has a nut block in the channel, a leg hanging down outside the cradle and a lip (12 thick, 20 long) that slides under the plate edge. Turning the screw closes both jaws together, which also centres the cradle. Lip top is 2 mm below the cradle underside when open; lifting the gripper 2 mm picks the cradle off the cones (lift 15 to clear the cone tips; checked).
- **Why the legs are long.** The body must pass over the work lying in the vees (the vees stand 100 above the cradle), so legs drop 166 mm (bar variant: work to d95) or 329 mm (disc variant: d230 discs). Body bottom to cradle top is 140 and 303 mm.
- **Why the short cradle is gripped by its ends.** A d230 disc is wider (230) than the cradle (200) and the jaws on the sides collide with it. The short cradle is therefore gripped at its y ends (140 apart, gripper turned 90 degrees), clear of the disc and the cones. The long cradle is gripped at its sides. The same parts serve both: the jaw lips are 56 wide and miss the cones and pad.
- **Checks (gripper.py).** Open (33 mm travel) 14 mm of clearance to the cradle; at engagement 2 mm; no overlaps with cradle, vees, work, station plate, cones or pad for long/d95 work, short/d230 disc and short/d95 bar; lifted 15 the jaws clear the station by 11 mm (long) or 22 mm (short). Gripper mass 14.0 kg (bar) or 16.9 kg (disc): with cradle and work 44 kg (long, d95 x 370) and 37.5 kg (short, d230), inside the 50 kg limit.
- **Height needed (first estimate, superseded by section 12; it assumed a 60 mm coupling).** Wrist head underside at the stations: about 273 above the dock plate top (bar) and 436 (disc); at the chuck centre (y +225): 383 (bar) and 450 (disc). The wrist reaches 402. So **the disc cradle does not fit by 34 to 48 mm**, and the bar at the chuck has 19 mm to spare. Options: lengthen the lift travel by about 70 mm (rods 705 to 775, screw 755 to 825), or shorten the disc legs by holding discs lower in a different cradle. Not decided.

### Weak points

1. Height range as above.
2. Legs are 20 x 56 mm and up to 329 long hanging from a channel: stiffness and swing of the load are not calculated; the jaws should be checked for tipping of the load about the lip edge.
3. The screw is held by one collar; thrust at the other end is carried by a nut (standard hardware, not drawn). Thread zone 65 to 164 each side; the plain d20 shape stands for it.
4. The screw drive (shared axis module on the 10 mm stub) and jaw position sensing are not designed. No force control: closing depends on touch search.
5. The gripper body bolts on the 130 pcd pattern; the tool-changer adapter between it and the wrist head is not drawn.
6. Lip engagement is 19 mm with the cradle at nominal position; the capture is plus or minus 14 mm of open travel, not tested against the station positioning error.

## 12. Lift travel and tool changer (2026-12-10)

**Lift travel lengthened** (Joshua, 2026-12-10) from 410 to 500 mm in two steps (480, then 500 when the real coupling height came out): rods 795 long (was 705), lift screw 845 (was 755), top plate at z 785. Plans for `col_rod` and `lift_screw` changed and verify; column mass now 62.4 kg. The wrist head underside now reaches 8 mm below to 492 mm above the dock plate top.

**Tool changer.** Two new part types, each with specification, plan and checkable plan (verified): `cpl_hub` and `cpl_cover`. The rest is reused: `latch_slide`, `latch_screw`, `seat_cone` (dock variant) and new variants `seat_pad` tool (d20) and `pull_stud` tool (spigot 15, neck 60). `grip_body` changed: its top now carries the tool half (two cone spigot holes, one flat, M16 tapped hole), so the tool half is built into the gripper body and no separate tool plate is needed. Specifically, the gripper body top has the three seats and the stud; the wrist half is hub, cover, slide and screw.

- **Wrist half:** a 140 x 230 x 40 hub with the same pocket, stud bore and screw bore as the dock's arm base, so the wedge slide and latch screw are reused unchanged; a 20 mm cover retains the slide (0.2 clearance) and carries the wrist bolts (four M12 through hub and cover into the wrist head's tapped holes). Seats on a smaller triangle: cones at (-50, +-80), flat at (50, 0) in hub coordinates (gripper turned 90 degrees under it, so the 230 length runs along the gripper).
- **Checks (coupling.py, arm.py):** seating gaps 0.000 at both cones and the flat; latched, half-open and open slide as at the dock (only the slide/screw thread overlap; stud head to slide 0.004 latched, 2.1 open); no overlaps of the whole arm with gripper at lift 0, 240, 500, ext 0, 160, 320 and roll 0, 45, 90. Tool-changer stack under the wrist head: cover 20, hub 40, gap 30.2, gripper body 40: 130 mm.
- **Mass:** wrist half 13.3 kg; gripper (bar variant) 14.0 kg; the tool change adds up to 28.1 kg under the wrist. Whole arm now about 190 kg (1.86 kN).
- **Moment, full reach, with the tool and 50 kg load:** own weight 299 N.m + load 456 + tool 256 = about 1.01 kN.m. Stud tension at the 150 mm lever 1.01/0.15 - 1.86 = **4.9 kN** (before: 3.5), which is above the 3.7 kN worst case used so far: latch screw about 1.8 kN, 4.5 N.m. Rod load about 2.5 kN, bending about 35 MPa, tip droop about 1.1 mm (estimates scaled from the 0.55 kN.m case). Neck stress would be about 16 MPa, M16 root 33 MPa; fine, but the latch drive and the weak points of section 7 now carry 35 % more.
- **Height needed with the real stack (wrist head underside above the dock plate top):** stations: 303 mm (bar) and 466 (disc cradle). Chuck centre height: 413 (bar) and 481 (disc). Available 8 below to 492: the disc cradle at the chuck has 11 mm to spare; everything else more.

### Weak points

1. **Tool side moments are small, lever is short.** The tool seats form a smaller triangle with about 31 to 37 mm from stud to the nearest tipping edge. A misaligned grip or an acceleration of 1 m/s^2 on 50 kg at 0.5 m gives about 25 N.m, which is 0.8 kN at the stud; a load off-centre by 50 mm adds the same. Fine for the neck, but the cones then see lateral force through line contact.
2. **No rotary drive for the tool and no electrical path.** The gripper screw stub (d10 at the +x end) needs a shared axis module on the tool, and that needs power and signal across the coupling. Spring contacts in the hub underside are not drawn. Alternative: carry a drive on the wrist and a dog coupling through the stud bore.
3. **Tool stands** (to leave and take tools) are not designed: pad and cones on a stand plate, latch-open sensing, and the arm's route to them.
4. **Roll torque** passes through the coupling: cones in d24 holes (line contact) and the pad; no calculation for the torque of swinging a 50 kg load.
5. **Mass:** the tool change adds 28 kg at the tip; the column now moves 63 kg of boom load more than the first estimate.
6. **Only one tool (gripper) existed at this point.** The spreader beam is now drawn (section 16); the nut driver is drawn in section 17 and the key turner in section 18; their heights and weights may exceed the gripper's.

## 13. Electrical paths (2026-12-10)

**Principle** (follows the 2026-12-10 decision that trailing cables are out): no conductor flexes. Every joint passes current through sliding contacts, in the manner of 1890s collector rings and crane trolley conductors. Four circuits run end to end: P1 and P2 (power with the signal carrier on top, the rail-car scheme), E (earth and shield) and S (a spare for tool identity or latch sensing). Assumed 5 A per circuit; not calculated.

| Joint | Moves | Contact | Status |
|---|---|---|---|
| Dock plate to arm base | latch (clamped) | four spring pins in the arm base hub onto four posts through the dock plate, as at the tool coupling | **drawn (section 15)** |
| Turntable | unlimited rotation | collector rings on the stationary pivot pin, carbon brushes on the drum under the column; wires up the pin's centre bore | **drawn (section 14)** |
| Column carriage | 500 mm lift | four conductor bars on the column, a carbon-brush shoe on the carriage | **drawn (section 15)** |
| Boom ram | 320 mm | four conductor bars along the boom tube (outside, through a slot), a brush shoe on the ram | **drawn (section 15)** |
| Wrist roll | +-180 degrees | the same collector on the roll pin, brushes on the wrist arm; wires down the pin's centre bore | **drawn (section 14)** |
| Tool coupling | latch (clamped) | four spring pins in the hub onto four posts on the gripper | **drawn and checked** |

**Drawn: tool coupling contacts.** Three new part types, each with specification, plan and checkable plan (verified): `ins_bush` (hard rubber or fibre sleeve, variants hub 40 and post 66), `cpl_pin` (brass pin d6, 51 long) and `cpl_post` (brass post d6, 72.2 long). Changed: `cpl_hub` (four d12 sleeve bores through, at hub x -51, -38, 38, 51, y 125), `cpl_cover` (wire channel 120 x 25 x 8 under the cover, open at the hub end), `grip_body` (four d12 holes through at body x -125, y -51, -38, 38, 51, outside the screw channel); `coupling.py` places them. Spring and terminal screw are stock.

- Pin tip protrudes 4 mm below the hub underside, travel 6; with the hub on its seats the tips touch the post tops with 0.0 gap; sleeves clear the cover by 1.0 mm. No overlaps at the 8 arm poses of section 12.
- The wires leave the cover channel at the hub end and go up outside the wrist; where they go next (the wrist collector) is not drawn.

**Axis module on the gripper.** The shared axis module (lead-screw stage, clutch, ratchet stepper, limit switch) has no geometry yet. I put an envelope for it on the gripper's screw stub: a 100 x 80 x 80 box on the +x end (ASSUMED). It fits at the stations and at all arm poses (no overlaps), adds 5 kg (envelope volume as steel, so a rough upper figure). Tool mass under the wrist is now about 33 kg; moment at full reach about 1.06 kN.m; stud tension about 5.1 kN.

### Weak points

1. Most of the path is architecture, not geometry: five of the six joints.
2. Sliding contacts at 5 A on dirty steel and oil: wear, arcing and noise are unknown. The carrier signal over sliding contacts is untested here; the 1890s lacked the receivers anyway (G1).
3. Spring pins must hold contact with the cones seated to 0.1 mm; with 6 mm travel they should, but the pin sleeves can be damaged when a tool is dropped on its stand.
4. Four wires through the cover channel and the wrist head: the route from the channel to the wrist pin has no space allocated yet.
5. The collector at the turntable has a hard fit: the pivot pin end is already used by the preload nut.
6. Safety: the pins carry power with the tool uncoupled; no shroud.
7. The axis module envelope is a guess.

## 14. Collector (2026-12-11)

One collector design is used at the wrist roll pin and at the turntable pivot pin (I had planned two sizes; both pins end in the same d30 stub, so one size serves). Five new part types, each with specification, plan and checkable plan (all verified): `col_sleeve`, `col_ring`, `col_spacer`, `brush_bar` (variants wrist and turn) and `col_drum`. Changed (plans verified): `wrist_pin`, `turn_pin`, `wrist_head`, `wrist_arm`, `cpl_cover`, `turn_deck`. `collector.py` builds the stack; `arm.py` and `stations.py` place it.

- **Stack:** a d30 pin end carries a hard rubber or fibre sleeve (OD36 ID30, 39 long), four brass rings (OD48 ID36, 6 wide) separated by five insulating washers (3 thick), clamped by a stock M30 nut (not drawn). Ring pitch 9. Each ring has an M4 terminal hole; the sleeve has four radial wire holes 90 degrees apart, so the four rings are wired at four angles.
- **Wires in:** both pins are bored d10 along the axis, with four radial d5 holes to the ring heights. At the wrist the wires come from the tool coupling: cover channel (20 x 8, from the pin sleeves at y 125 inwards), a d10 hole up through the cover and the wrist head, then the pin bore. At the turntable the wires come from the dock side: a groove (20 x 8) in the deck underside from the deck edge to the centre and a d10 hole up to the pin bore. The groove lies over the slide (slide top 0.2 below the deck underside, groove above), the stud head is below it.
- **Brushes:** carbon brushes (stock) and springs in four d10 bores in an insulating bar; the bar's tip is 2 mm off the ring surface, brush protrusion bridges it. Wrist bar: 24 long, on the foot top beside the roll axis, bolted up from below through two d9 holes (counterbored) in the foot. Turntable bar: 54 long, inside the drum wall, bolted through two d9 holes in the wall, its mount face follows the drum radius.
- **Turntable drum:** the pivot pin's stack (41 to 80 above the table top) does not fit under the column base, which is 55 above the table top at lift 0. So a steel drum (OD200 ID160, 90 high, 7.4 kg) now sits between the table and the column base, and **the whole column and boom are 90 mm higher** (`stations.DRUM`). The six column bolts pass through the drum wall. Wrist heights relative to the dock plate top become 82 to 582 (were 8 below to 492 above); needed 303 to 481, so the lift travel could be cut by up to about 90 (back to about 410) if the mass is wanted; not changed (and withdrawn in section 17: the nut driver needs lift 482 of 500).
- **Checks:** all new and changed parts valid single solids, plans verify; sleeves fit the pin ends (0.0 gap), stack 2.0 above the pin shoulder, bar tip to ring 2.3 mm at both joints; no overlaps with the rest of the arm at the 8 poses of section 12; no overlaps of the arm on the dock with the lathe, stations and drives.
- **Mass:** drum 7.4, collectors about 0.5 each, bars 0.2 each; arm total on the dock with the tool about 204 kg (2.0 kN); stud tension about 5.0 kN at full reach (unchanged in effect: the drum is on the axis).

### Weak points

1. Brush wear, brush pressure (spring stock, not drawn), ring wear and oil: no life estimate. Carbon brushes were standard on 1890s generators, but at 5 A per ring on a slow-turning pin the film conditions are unknown.
2. The carrier signal over a ring and brush contact has contact noise; it needs a receiver design (G1).
3. Brush leads and the wires beyond the brush bars (to the column, boom and the drive modules at the turntable and wrist) are not drawn.
4. The stationary supply wires to the groove in the deck come from the dock contact pins, which are not drawn (the arm base hub has no pin bores yet and the dock plate no posts).
5. Four wires fill the d10 bore; stripping and placing the leads through radial holes at four angles is a hand job with no process plan.
6. The 90 mm drum raises the boom; tipping about the dock seats is a little worse for horizontal loads (centre of mass higher), not checked.
7. Insulation of the drum from the table: the drum is steel on steel; the brush bar insulates the brushes, so the drum and column are at earth: the earth circuit E must use the frame, not a ring (one ring is spare).

## 15. Dock contacts and column and boom conductors (2026-12-11)

**Dock contacts.** Same parts as the tool coupling: four spring pins (`cpl_pin`) in insulating bushes (`ins_bush` hub, 40 long) in `arm_base` at hub (44|60, +-14) on the +x spoke, so the dock plate has material under them. Posts are `cpl_post` variant dock (62.2) in `ins_bush` variant dockpost (56) through four d12 bores in `dock_plate`. A cross channel (68 x 40 x 8) in `turn_deck` joins the wire groove of section 14 to the pins. Pin tips touch the post tops (0.0 gap), no overlaps with hub or plate. The posts' lower ends (terminals to the rail-car supply) are not drawn.

**Column conductors.** On the carriage's +y side, a hard-rubber strip (`cond_strip`, 750 long, four grooves 6 x 2 at 9 pitch) carries four brass bars (`cond_bar`, 740 long, 0.5 proud), backed by a steel bar (`cond_back`, 790). Two brackets (`cond_bracket`, bottom and top variants) bolt the back bar to the base and top plates (M10 tapped in `col_base`, `col_top`). The shoe is `brush_bar` variant shoe_col (four carbon brushes) bolted to the carriage side (two M8 in `col_carriage`). Brush tip to bar 2.5 mm at lift 0, 250 and 500; bars cover z 35..775 and the shoe runs 141..669.

**Boom conductors.** A slot (352 x 20 x 48) in the +y side of `boom_tube`; a steel channel (`boom_back`) outside carries a boom strip (336 long) and four bars (330 long) facing the ram. The ram carries a short shoe (`brush_bar` variant shoe_boom) on two bolts through the ram wall (`ram_tube` holes); wires go through d10 holes in `ram_head` and `wrist_arm` to the wrist brush bar. Brush tip to bar 2.5 mm at ext 0, 160, 320 (bars x 111..441, shoe 102..450 at ext 0..320, so the shoe has the bars along its full range). Shoe to tube 0.5 mm.

**New part types (5):** `cond_strip`, `cond_bar`, `cond_back`, `boom_back`, `cond_bracket` (G3 count 35 to 40), each with specification, plan and checkable plan. Changed with plan lines added: `dock_plate`, `arm_base`, `turn_deck`, `col_base`, `col_top`, `col_carriage`, `boom_tube`, `ram_tube`, `ram_head`, `wrist_arm`, `brush_bar` (new variants), `cpl_post`, `ins_bush`. All 18 verify against their plans.

**Checks:** all valid single solids; no overlaps at the 8 tool poses and 5 reach poses of arm.py; no overlaps of the arm on the dock with the lathe, stations and drives. Column mass 68.3 kg, column plus boom 136 kg (conductor parts add under 3 kg); stud tension and moments change by no more than a few percent (not recomputed).

### Weak points

1. Wear of bars and brushes, spring pressure (brush springs are stock, not drawn), dirt and oil on bars open to the shop: no life estimate. Hard-rubber strips in a machine-shop environment (swarf, coolant) may short; no cover drawn.
2. Wires from the shoes to the carriage side and from the bar ends to the supply (the lower ends of the dock posts and the column and boom bars) are not drawn.
3. The slot weakens the boom tube (about 8.6 percent of the circumference at the slot, over 352 mm); no bending check.
4. Bolt details of the bars and strip (clamp, screws, spacing) are not drawn; the strip is held by the back bar only.
5. The shoe on the ram is one brush bar of four brushes at pitch 9; misalignment of 4.5 mm across the strips would short two circuits.
6. Earth E uses the frame; the four bars carry P1, P2, S and one more circuit, so the fourth bar is spare (assignment not decided).
7. The rail-car side of the dock posts and the supply bus are not drawn.

## 16. Spreader beam (2026-12-11)

The beam reuses the gripper body and screw (tool half, channel, two-hand Tr20x4 screw, axis module envelope) and changes only the jaws: `grip_jaw` gets two fork variants, so there is **no new part type** (40 stays). The fork has a short leg and a 28 long lip with a 22 wide slot ending in a half circle; closing the screw moves both lips inward under the heads of the two M16 lift studs until the slot bottoms rest on the necks (d20). Lip top is 4 mm under the head underside; lifting 4 mm hangs the load on the head undersides. The studs and head (d32, underside 40 and top 50 above the plate face) are unchanged.

| Variant | Leg drop | For | Stud pitch | Why |
|---|---|---|---|---|
| `fork_steady` | 28 | steady rest (studs at x +-75, plate face y125) | 150 | body bottom 52 above the plate |
| `fork_tail` | 104 | tailstock (studs x -62 and 48, base face y-96) | 110 | the tailstock body stands 126 above the base between and beside the studs, so the beam must pass over it |

Two tool stands will be needed (two beams), but the body, screw and tool half are the same. `verify_plan.py` now accepts `part:variant` (plan `plans_x/part_variant.txt`), so the variants have verified plans (`grip_jaw_fork_steady`, `grip_jaw_fork_tail`; the old bar and disc variants are still checked only through the geometry). `spreader.py` places the beam over the studs in the lathe frame; `swing.py` swings the whole arm to each job.

- **Engagement:** the jaws open 30 mm beyond the closed position; the lip tip clears the neck by 3 mm when open, 0.0 when closed. The jaw nuts stay inside the screw thread zone (x 65..164 each side: jaw positions 66..96 for the tailstock, 86..116 for the steady).
- **Clearances (spreader.py):** no overlaps with the lathe, tailstock or steady rest at open, half and closed, with the axis module envelope on either side.
- **Swing check (swing.py):** from the dock (x720, z-390) the turntable angle, boom extension, wrist roll and lift are solved for each job. Tailstock studs (tip -480): R 782, turntable 158.5 degrees, ext 172, roll 21.5, lift 305. Steady studs (z -300): R 723, turntable -174.4 degrees, ext 113, roll -5.6, lift 451. Also tailstock tips -250, -300, -350 and -600 and steady positions z -150, -520 and -700: all in range (ext 113 to 223, lift 305 or 451 of 500) and no overlaps of the arm with the lathe, stations or dock. A tailstock tip nearer than about -250 is not a valid position (the base hits the saddle) so it is not an arm limit.
- **Heights:** wrist head underside 162 (tailstock) and 307 (steady) in the lathe frame, inside the -158 to 342 the lift gives.
- **Mass:** beam 17.8 kg (tail) or 16.4 kg (steady) including the axis module envelope; with the tailstock (12.4 kg) or steady (9.4 kg) about 30 or 26 kg, below the gripper cases, so the section 12 moment and stud tension stand.
- **Balance:** the tailstock centre of mass is 4.6 mm off the stud line in z and 6 mm above the head undersides; the steady's is on the line and 22 below. The tailstock load makes about 0.56 N.m about the stud line against about 1.6 N.m available from the lip arms.

### Weak points

1. **Tailstock hangs nearly unstable:** its centre of mass is above the supports, held by the lip arms alone (margin about 3 to 1 in couple); the studs sit 11 and 17 mm from the body, with no side stop.
2. **Back-driving:** nothing locks the Tr20x4 screw; the jaws could open under load if the axis module clutch fails. The lip would then slide off the neck.
3. **Search:** closing needs the studs within about 3 mm of nominal in x and about 11 in y (arm lip width); touch search for the studs is untested.
4. The beam hangs on the heads only; a stud pulled out of its tapped hole (M16, 20 mm engaged in the base, steel) is not checked; 120 N is small.
5. Two beams and their stands (with the gripper, three tools) are not designed; the tool stands are still open.
6. The stud pitch is fixed per beam; a future tailstock with different stud positions needs a new variant.

## 17. Nut driver (2026-12-11)

Two new part types, each with specification, plan and checkable plan (verified): `drv_body` and `drv_spindle`. Three variants of existing types were added, each with a verified plan through `part:variant`: `gear_fixed` drv_wheel (48 teeth, module 1.5, bore 24, key 6) and drv_pinion (16 teeth, bore 10, key 3) (since section 25: drv2_wheel 54 teeth and drv2_pinion 22 teeth; drv_wheel is gone, drv_pinion stays for the turntable), and `col_bush` drive (OD30, ID24, 20 long). The arm is now 42 part types. `driver.py` assembles the tool; `arm.tool(variant="driver")` and `swing.py drivers` place it.

- **Layout.** The body has the same tool half as the gripper (cones, flat, M16 stud, four contact sleeves at x -125), so it hangs on the same tool changer. A gear block (x 60 to 215, 30 deeper) has a pocket open to the +y side holding a wheel on the spindle (x 105) and a pinion (x 153) on the output shaft of the axis module, which hangs below the block (envelope 100 x 80 x 80, ASSUMED). Ratio 3: 10 N.m at the bolt needs 3.3 N.m at the module shaft.
- **Spindle.** d24 steel shaft, 12 square tip with 1.5 chamfers, 300 below the body, in two bronze bushes (roof and floor of the pocket), keyed to the wheel (seat 30 long) so it can float 10 mm up against a standard spring under a collar; an M16 stop nut on the neck rests on the roof when the spring has pushed the tip down. The tip enters the 12 square socket of the clamp bolt 6 of 8 mm. The model shows the square with zero clearance; real clearance about 0.1 to 0.2.
- **Why 300 long.** The body must pass over the steady frame studs (heads 175 above the base plate), and the gear block hangs 30 below the main block, so its bottom must be above y 177. The bolt is at the base level (head top -86), so the spindle is 300 long. The spindle (r12) clears the steady frame side face by 3 mm.
- **Which way round.** The gear block and module must point away from the lathe: bolts at +x take the body with +x along the lathe +x, bolts at -x take the body turned 180 degrees (wrist roll). This also puts the arm's wrist 20 to 70 mm nearer the dock, so the 610 mm minimum reach is respected (the steady bolts at x +-125 need a centre at x +-20).
- **Checks.** Parts valid; no overlaps in `driver.py` (wheel to pinion 0.08 as the model backlash; spindle and stub fit with 0.0); stop nut top 56 above the body at rest, 66 pushed up, under the hub (70.2). `swing.py drivers`: both tailstock bolts (x +-79) at tips -250, -350 and -600, and both steady bolts (x +-125) at z -150, -450 and -700: all reachable (extension 90 to 256 of 320, lift 481.5 of 500) with no overlaps with the lathe, tailstock, steady, stations or dock.
- **Mass.** Driver 21.7 kg (module envelope as steel); centre of mass 79 mm from the roll axis, so a tipping moment of about 17 N.m at the tool changer (no payload), inside the stud's capacity (0.5 kN at the 34 mm lever).
- **Loads.** Wheel tooth bending about 39 MPa (wheel) and 52 MPa (pinion) at 10 N.m; spindle shear 11.5 MPa; side load of 50 N at the tip deflects it 0.1 mm.

### Weak points

1. **Lift travel is nearly all used:** 481.5 of 500 at every bolt, because the wrist head underside has to reach 338 of the 342 available. The earlier idea of trimming the lift is withdrawn. A shorter driver would need the studs shorter or the tailstock studs fitted with a lower stud for the steady.
2. **The torque limit is not designed:** it rests on the clutch of the shared axis module being set to 3.3 N.m at its shaft, and nothing measures the 10 N.m. The module is still an envelope.
3. **Search tolerance:** the lead-in is 1.5 mm each side and the socket is 12 square; locating the bolt head to better than 1.5 mm by touch is untested; if the square lands on the head edge the spring lets it ride up (10 mm) but the arm must know to turn the spindle until it drops in.
4. **Wheel and pinion axial position** (6 mm of play, stock washers) and the 0.08 backlash are as modelled; gear alignment depends on the pocket centre distance (57 +-0.03 since section 25).
5. **Spring and collar** are stock and not drawn in place of the spring force: pressing force on the bolt head (about 20 N at a guess) is not set.
6. **Reaction torque** (10 N.m about the wrist axis) goes into the wrist roll axis, whose holding is not designed.
7. The 300 mm cantilever spindle turns at the bolt's own thread; a bolt that binds twists it (shear 11.5 MPa at 10 N.m, yield far away) but the stop is the module clutch, see 2.

## 18. Chuck key turner (2026-12-11)

Two new part types, each with specification, plan and checkable plan (verified): `key_body` and `key_shaft`. The chuck's own `drive_key` (tongue key, 10 diameter, 72 long) is reused as the tip, and `col_bush` gets a variant `key` (OD24, ID16, 20 long; plan verified). The arm is now 44 part types. `keyturn.py` assembles it; `arm.tool(variant="key")` and `swing.py keys` place it.

- **What it turns.** The chuck's worm drives the cam ring; its slot (5 wide, 5 deep) is at the **+x end** of the worm, at y 68, z -17 in the lathe frame, reached through a d12 bush bore in the chuck body from the +x side (the dock side). The key points along -x, tongue thin across z and long along y; the tip sits at x 24.2 (the key shoulder stops on the journal end face 0.2 short of the slot floor).
- **Layout.** The body has the standard tool half; a lower block (90 x 70 x 80) carries a d16 shaft on the axis 50 below the body, in two bronze bushes. The shaft's front end has a d10 socket (24 deep, cross pin d3) holding the key, 48 of it protruding; its rear end has a keyseat for the coupling of an axis module (envelope 100 x 80 x 80, ASSUMED) behind it, hung under the main block. A standard collar and spring behind the rear bush push the shaft forward against a stop; the key floats 12 mm back.
- **Reach and clearance (swing.py keys).** Wrist at x 102, turntable -148.9 degrees, extension 112 of 320, lift 391.5 of 500, wrist underside 248 above the dock plate's level. No overlaps with the chuck, headstock, saddle, steady, tailstock, stations or dock. Key clears the body (OD) by 1.0 and the worm bush by 0.01 (a journal-size fit, the key is the same diameter as the worm journal).
- **Mass.** 18.1 kg with the module envelope as steel; centre of mass 54 mm behind the roll axis, tipping moment about 9.6 N.m at the tool changer, with no payload.
- **Torque.** Not known: the torque needed to clamp the chuck is not in the design record. I assume 3 N.m at the key, direct from the module with no gearing.

### Weak points

1. **Key torque is a guess** (3 N.m): the chuck torque to grip the work (and the cam ring's friction) has not been calculated; the detent that holds the spindle is not checked for it. The limit must come from the axis module clutch.
2. **The spindle angle has to be right:** the worm is at the top (y 68) only when the spindle sits at the detent position facing up; indexing the spindle to it is part of the lathe's own control and not designed.
3. **The key must find the slot:** it enters the d12 bore with only the lead-in chamfers; the slot is 5 wide against a 4.9 tongue, so the key has to be turned to the slot by feel (the spring lets it ride on the end until the turn aligns it); untested.
4. **Fit of the key in the bush bore:** 0.01 mm of clearance in the model between the key and the worm bush bore; real parts need clearance.
5. The stop collar, spring and the pin through the key are standard hardware, not drawn; the shaft's coupling to the module (a sliding keyed hub) is not drawn.
6. Float: 12 mm of travel with the spring force not set (tip force against the worm).
7. Reaction torque (3 N.m) goes into the wrist roll axis; its holding is not designed.

## 19. Tool stands and the raised dock (2026-12-11)

Two new part types, each with specification, plan and checkable plan (verified): `stand_plate` (12 thick bench plate, three variants grip, drv, key) and `stand_post` (d30 rod, d16 spigot, blind M10 hole; seven variants of different height, `driver_pad` is d19.5). `grip_body`, `drv_body` and `key_body` each got two d16 holes (x -60, y +-50) for the stand cones; plans re-verified. The arm is now 46 part types. `stands.py` builds and checks the stands; `python swing.py pickups` places the arm at each one.

- **Decision to flag: the dock plate rides on the rail car.** The dock plate top is now `DOCKY` = bench + 150 (y -90), not bench + 15. The car (section 22) is the dock support frame; this gives the lifts 135 mm more room. Lifts in sections 16 to 18 are therefore stale; new values: tail bolts 346.5, steady studs 315.5, tailstock studs 170.5, key 256.5 (of 500). Nothing overlaps the lathe or drives (`stations.py`).
- **Stands.** Six stands on the bench in an arc about the dock at 20 degree spacing (251 mm apart): gripper (bar jaws, -50), gripper (disc jaws, -30), spreader tail fork (-10), spreader steady fork (10), nut driver (30), key turner (50). Radius 720 (extension 110), except the bar gripper at 800 (extension 190) and the key turner at 900 (extension 290), which lie further out so that they clear the right-hand rail and its hooks (section 22). Each tool lies with its body +x pointing radially outward and rests on two cones (tool x -60, y +-50) and two pads, so the pick-up has roll 0 and the wrist only lifts and lowers. The post heights differ (40 to 316) so that every body bottom is at the height the lift reaches.
- **Checks.** All six tools seat with 0.000 gap; no overlap between tools, stands, lathe, stations and dock. The arm at each stand (turntable = stand angle, roll 0, extension 190, 110, 110, 110, 110, 290): lifts 87, 250, 25, 24, 221 and 11 of 500, no overlaps with anything including neighbouring stands and (after section 22) the track. (At 16 degree spacing the wrist roll module of section 21 reached over the next stand's tool, so the spacing stays 20.) (The first steady-fork stand needed a taller post: its lift was -26.)

### Weak points

1. **The stand positions are not located by touch:** the arm finds a tool by the cones only through the same touch search as at the dock; the lead-in of the cone holes is 1 mm; untested.
2. **The rack is fixed to the bench by bolts only** (d9 holes, 4 per stand); how the bench plate is located to the dock (so the arc is right to 1 mm) is not designed.
3. **Arc position depends on the car:** if the car parks short of the dock position the whole rack is wrong; the parking stop (section 22) must be placed to that accuracy.
4. **The driver's pad posts (d19.5)** are thin for a 21.7 kg tool: stress is small (1 MPa) but they bend if bumped.

## 20. Turntable rotation drive (2026-12-11)

Two new part types, each with specification, plan and checkable plan (verified): `tt_frame` and `tt_shaft`. Changed: `turn_table` (now cut as a ring gear, module 2.5, 90 teeth, 30 wide, tip circle still 230; plan verifies with a `GEAR` step), `arm_base` (four M10 tapped holes in the +x spoke), and variants of existing types with verified plans: `gear_fixed` tt_pinion (module 2.5, 18 teeth, bore 15, key 4) and `col_bush` tt_low (OD22 ID15 17.5 long) and tt_top (12 long). The wheel is the existing `gear_fixed` input variant (module 1.5, 40 teeth, bore 15) and the module pinion the existing drv_pinion (16 teeth). The arm is now 48 part types. `turndrive.py` assembles it; `stations.arm_dock` places it (stationary, so `swing.py` leaves it still while the arm turns).

- **Layout.** The pinion (18 teeth) meshes the table's ring gear at the +x side (centre distance 135, ratio 5) on a vertical d15 shaft in two bronze bushes, 5 mm clear of the deck. Above the pinion the shaft carries a 40-tooth wheel, driven by a 16-tooth pinion on the axis module's output (centre distance 42, ratio 2.5), so the total ratio is 12.5. The axis module (envelope 80 x 100 x 80, ASSUMED) sits on the frame plate, its output shaft vertical at x 177.
- **Why a second stage.** The module is 80 tall and cannot sit under the pinion: the table is only 31.5 above the spoke. On the plate beside the pinion its output top is at 122, so the module shaft is above the table level, and the second stage brings the drive to the pinion shaft. The gears sit at z 124 to 136, clear of the drum (103.5 to the drum wall, 3.5 mm) and of the column base (181.5).
- **Frame.** One plate (x 120..300, y +-50, 12 thick) on the +x spoke, four M10 bolts into the spoke at (160, +-22) and (255, +-22); a bush block under the table (x 120..150); a post at x 270..300 carrying a top arm (z 150..162) with the upper bush. Frame 3.9 kg, whole drive 9.7 kg with the module envelope as steel.
- **Checks (turndrive.py, stations.py, swing.py).** All parts valid single solids; no overlaps between frame, shaft, gears, bushes, module, table, deck, drum and arm base; ring gear to pinion and wheel to module pinion 0.08 (the model backlash); frame to deck 5.0, to drum 20.0, module to pinion 8.3, wheel to module 2.5; no overlaps with the lathe, stations or drives. Swing checks for spreader, driver, key and tool-stand poses: no overlaps with the new frame (a tailstock tip at -200 stays an invalid position, as before).
- **Loads (hand calculation).** Friction to turn the table 35 N.m (light preload) to 130 N.m (section 8), so 7 to 26 N.m at the pinion and 2.8 to 10.4 N.m at the module shaft. Tooth force at the pinion 1.16 kN at 26 N.m: Lewis bending about 50 MPa (pinion), 39 MPa (ring gear). Wheel and module pinion at 10.4 N.m: pitch force 0.87 kN, Lewis bending about 164 MPa on the 12 wide 16-tooth pinion, which is high for mild steel; hardened steel or a wider face is wanted. Pinion shaft bending about 65 MPa at the pinion (span 88). Frame bolts about 0.4 kN each, M10 is far above this.
- **Speed.** Not designed: with the total ratio of 12.5, one module shaft turn moves the table 28.8 degrees, so a 180 degree swing is 6.25 module turns.

### Weak points

1. **Module torque and speed are assumptions** (about 10 N.m at its shaft, an envelope); the clutch or limit that protects the gears (the table's friction is not measured) is not designed.
2. **The 16-tooth module pinion is overloaded** at the high end of the friction range (164 MPa Lewis); the option is hardening it or using 24 teeth with the module moved out (frame change).
3. **No angle sensing.** The turntable position is found by touch only; backlash between the ring gear and pinion (0.08 per mesh, real ones 0.1 or more) and between the two stages adds up to about 0.3 degree at the table edge (about 1 mm at R 610).
4. **Shaft weight and the pinion's axial position** rest on a stock collar not drawn; the 2 mm between the bush top and the pinion is for it.
5. **Tooth cutting.** The ring gear (m2.5, 90 teeth, 230 OD) needs a dividing head that takes a d230 blank, as on the lathe's gears; that capacity of the dividing head is not checked.
6. The frame is a milled block of mild steel plate and bolts to a spoke that is only 60 wide (hole edge 3.7 from the spoke edge), and the plate overhangs the spoke by 20 each side under the module.

## 21. Axis-drive mounts (2026-12-11)

Two new part types, each with specification, plan and checkable plan (verified): `idler_pin` and `mod_bracket`. Variants of existing types, with verified plans where the plan system takes a variant: `gear_fixed` bm20 (module 2, 20 teeth), bm30 (30 teeth) and roll_pinion (module 2.5, 16 teeth, 26 wide); `stand_post` lift_mod (45) and hub_mod (d24 x 28); `col_bush` tt_low and tt_top (section 20). Changed, plans verified: `col_top` (four spigot holes), `col_carriage` (three pin holes), `arm_base` and `cpl_hub` (two post holes in the hub end face), `wrist_head` (now a ring gear, module 2.5, 62 teeth, tip circle 160). The arm is now 50 part types. `modules.py` builds the mounts; `arm.py`, `coupling.py` and `stations.py` place them.

Axis module = the shared envelope (100 x 80 x 80, ASSUMED); each mount puts one where it fits and feeds the screw or pin.

| Axis | Where the module is | How it drives | Torque needed (hand calculation) |
|---|---|---|---|
| Lift screw | on the column top plate, on four posts (`stand_post` lift_mod) above the screw end (z 850) | direct on the screw end | 3.5 N.m to raise 1.7 kN (Tr20x4, mu 0.15), about 4.2 with the collar; the screw self-locks when lowering |
| Boom screw | on the carriage's -y side face (touching, y -215..-135), shaft pointing forward | gear chain in the 20 mm gap between the carriage face and the boom flange: gear A (20 teeth, module 2) on the screw stub, idlers B, C, D (20) on `idler_pin`s pressed 6 deep into the carriage face, gear E (30 teeth) on the module shaft; all 12 wide, ratio 1:1.5 | 0.3 N.m (ram friction about 150 N on a 4 mm pitch screw) |
| Wrist roll | on a bracket (`mod_bracket`) bolted to the +y side of the wrist arm foot, module above the plate | module shaft d15 down through a bronze bush into the pinion (16 teeth, module 2.5) meshing the ring gear on the wrist head (62 teeth, ratio 3.9) | 3 N.m at the head (assumed), 0.8 N.m at the module |
| Dock latch screw | behind the hub end of the arm base, two `stand_post` hub_mod posts into the hub end face | direct on the latch screw stub (y 140..165) | 4.7 N.m at the design case (below) |
| Tool latch screw | the same on the wrist half of the tool changer (`cpl_hub`) | direct | 4.7 N.m |

Why the boom drive is a chain: the lift screw runs vertically at x -60, y 0 through the carriage, so the boom screw cannot be reached from behind the carriage. The only open place is the 20 mm gap, so the gears run in the gap out to the side of the carriage (past y -135) where the module fits. (The lift screw is not moved: the rods at y +-80 leave no other place.)

- **Checks.** All parts valid single solids. `arm.py` (8 poses) and `swing.py` for the spreader, nut driver, key turner and all six tool-stand pick-ups: no overlaps with the lathe, tailstock, steady, stations, dock, tool stands, track or the other arm parts; the same stations (`stations.py`). Gaps: lift module on its screw 0.0 and posts 0.0; gears A to B, B to C, C to D, D to E in contact with no overlap; chain to the flange 2.0 and to the carriage 6.0; module to carriage 0.0; roll pinion to ring gear 0.08, to the bracket 3.0; bracket to foot 0.0, module to foot 12.0. The chain gear phases and the roll pinion phase are found by search in `modules.py`; the head's ring gear is drawn at roll 0 and the model does not turn it with the roll (it is a disc of teeth, so only the phase of the pinion matters).
- **Mass added to the arm:** lift 6.1 kg, boom 5.8, roll 6.3, dock latch 5.2, tool latch 5.2 (module envelopes as steel, 5 kg each); turntable drive 9.7 kg (section 20). Arm above the dock now 211 kg without a tool, about 249 kg with the gripper; full-reach moment about the table axis 700 N.m (own weight and tool) plus 456 N.m for 50 kg at 930, 1.16 kN.m; stud tension at the 150 mm lever 1.16/0.15 - 2.44 = **5.3 kN** (design value was 3.7), latch screw about 1.9 kN, 4.7 N.m.

### Weak points

1. **The five module envelopes are guesses** (size, shaft position, torque); each position was chosen to fit and was not required by a real module.
2. **The boom chain in a 20 mm gap**: five gears and three pins running in an open slot against the carriage face and the flange; no cover or oil path; the pins are 6 mm deep in the carriage (the rod bush bore is 4 mm away from a longer pin); the idler pins carry only 20 N of tooth force but have no retaining ring drawn.
3. **The latch screws are the weakest drive:** 4.7 N.m at the design case rises with the 5.3 kN stud tension (up from 3.7 kN); every earlier latch figure (sections 7, 12) is 43 percent low. The latch screw (Tr12x3) is not recomputed; the wedge preload was already only nominal.
4. **Roll torque is assumed** (3 N.m), as is the roll's friction in the bronze bush under a 38 kg tool at 610 to 930 mm.
5. The head ring gear is drawn static; at some roll angles the pinion and a head tooth could meet tooth to tooth in the real mechanism (the model has half a pitch of freedom).
6. The mass added (about 28 kg at the wrist and column) raises the tool-end moment by about 15 percent, which is already in the 1.16 kN.m above.

## 22. Dock support frame and rail car (2026-12-11)

Seven new part types, each with specification, plan and checkable plan (verified): `car_beam`, `car_tie`, `car_post`, `car_axle`, `car_wheel`, `car_rail`, `park_hook`. Also `col_bush` variant car (OD35 ID25 60 long; plan verified), the existing `gear_fixed` d48 and d24 (module 2, 48 and 24 teeth, bore 25) as the drive, `cond_strip`/`cond_bar` variants track and the existing `brush_bar` shoe_col for the track conductor (variants checked through the geometry only). The arm is now 57 part types. `car.py` builds the car and track in the dock frame; `stations.items()` places it. **Design decision (mine, to confirm):** the dock plate rides on the car, 150 mm above the bench; section 19 says why. The car is therefore the dock support frame.

- **Layout (dock frame, bench 150 below the plate top).** Two side frames (steel bars 60 x 50 x 640) along the track at x +-320, joined by three ties (40 x 50 x 580) at y -208, 0, +208. Three posts (d40 x 35, spigots into the tie and through the dock plate's three support holes) at (-120, +-208) and (240, 0) carry the plate. Two axles (d25 x 820) at y +-290 turn in bronze bushes in the side frames; wheels (tread d90 x 40, flange d110 x 8 on the inner side) are pressed on, the flanges run 2 mm clear of the frames. Rails: steel flat bars 60 x 15 x 1500 laid on the bench at x +-390, bolted every 250. Wheel tread touches the rail (0.0 gap). Height of the underside of the ties above the bench 35, wheels' flange 5.
- **Drive.** One axle (y +290) carries a 48-tooth gear (keyseat 6 x 3), driven by a 24-tooth pinion on the shaft of an axis module outside the end of the side frames (y 322..402, ASSUMED envelope); ratio 2, gear mesh 0.08 (model backlash). Rolling resistance of bronze bushes on a d25 axle: about 107 N for the whole 3.4 kN, so 4.8 N.m at the wheels and 2.4 N.m at the module; the driven wheels carry half the weight, adhesion at mu 0.15 is 255 N.
- **Power.** The track conductor is the column conductor again at track size: a hard-rubber strip (1500 long) with four bars on the bench at x 179..221 (under the middle tie) and a four-brush shoe hanging under that tie; brush tip to bar 2.5. The wires from the shoe to the lower ends of the dock's contact posts and to the car module are not drawn.
- **Hold-down.** At a parking place four hooks (`park_hook`, bolted to the bench) have their arm 1 mm over the tread of each wheel, so a wheel cannot lift when the arm leans out. The hooks are drawn only at the dock position.
- **Track extent.** The rails run y_d -540 to 960 (lathe z 150 to -1350), so they stop before the spindle drive's feet (lathe z 165 to 200, x 280 to 320). Nothing on the bench between the rails but the stations; rails and hooks clear the lathe, drives, stations, dock, the arm and the tool stands. Rack of stands: radii 800 and 900 for the outer two (section 19).
- **Checks (car.py, stations.py, stands.py, swing.py).** All parts valid single solids; no overlaps among the car, dock plate and its contacts; gaps frame to tie 0.0, post to tie 0.0, post to dock plate 0.0, wheel to rail 0.0, hook to wheel 1.0, shoe to bar 2.5, flange to frame 2.0. Whole arm on the dock: no overlaps with the lathe, drives, stations, car or track; pick-up and work poses: see below.
- **Mass.** Car 83.8 kg including the module envelope; rails 21.1 kg; dock plate 13.8 kg; arm 249 kg with the gripper: total on the rails about 347 kg (3.4 kN). Wheel load 0.9 kN each at rest.
- **Stability (hand calculation).** The arm's overturning moment about the table axis: 840 N.m at a station pick-up (R 720, 44 kg), 913 N.m for a 37.5 kg disc at the chuck (R 820), 1156 N.m at full reach with 50 kg. Restoring moment about a rail: 3.4 kN x 0.39 m = 1.33 kN.m. Factors 1.6, 1.5 and 1.15. The last is too small without the hooks; with the hooks the wheel cannot lift, and the full-reach case is held by the hooks, not by weight. Boom retracted and no payload: about 380 N.m, a factor of 3.5, which is the travelling rule.
- **Loads.** Side frame (60 x 50 bar) bending about 12 MPa under the post loads; tie about 9 MPa; wheel on rail line load about 43 N/mm at 1.7 kN, Hertz contact pressure about 190 MPa; axle torque only (bending outside the bushes 23 MPa).

### Weak points

1. **Stability at full reach is marginal** (factor 1.15 on weight, 1.0 on its own): the arm may not carry 50 kg at 930 mm without the hooks in place, and the hooks are drawn only at the dock; other machines need them too. Tipping when the wheel flange climbs a rail joint is not checked; rail joints (none drawn: one 1500 bar) and track levelling are not designed.
2. **Car position is only as good as the hooks, a stop and wheel slip:** there is no encoder and no hard stop drawn; the hooks do not locate the car along the track.
3. **The module and its mount** (outside the end of the side frames, 2 mm from the frame end) have no bracket drawn; the module's weight (5 kg) hangs off the side frame ends.
4. **The wires from the shoe** to the dock posts' lower ends and the module are not drawn, and neither is a cover over the track conductor; the hard rubber strip rides on the bench.
5. **Rails** are loose flat bars with six bolts and no joint; the bench holes are not part of the bench design.
6. **The conductor strip is 1500 long, the rail 1500**: the shoe leaves the strip at the track ends; the car's park limits are not set.
7. **Side frames are plain bars with bushes in bores 35 across a 60 bar** (wall 12.5 beside the bearing); no oil path.
8. **A 3.4 kN car on 40 mm treads** needs the bench to carry it; the bench is not designed and no bench loading is stated.

## 23. Latch recheck at the new stud tension (2026-12-11)

Sections 7 and 12 sized the dock latch for 3.7 kN (later 4.9 kN) of stud tension. With the modules, ring gear, car-borne dock and the 38 kg tool (sections 20 to 22) the full-reach case is 1156 N.m about the table axis and 2.44 kN of arm weight over the stud: tension 1156/0.15 - 2440 = **5.3 kN**. Same hand method as section 7, scaled (screw force 0.35 of the stud tension, the wedge self-locking at 3 degrees against a friction angle of 8.5):

| Item | At 3.7 kN (section 7) | At 5.3 kN |
|---|---|---|
| Latch screw force (Tr12x3) | 1.3 kN | 1.9 kN |
| Screw torque (mu 0.15) | 3.3 N.m | 4.7 N.m |
| Wedge release force | 0.9 kN | 1.3 kN |
| Stud neck stress (d16 neck) | 12 MPa | 17 MPa |
| M16 root stress | 25 MPa | 34 MPa |
| Spoke bending, dock plate | 33 MPa | 47 MPa |
| Spoke bending, arm base | 41 MPa | 59 MPa |
| Screw root (about d8.5): compression 33 MPa, torsion 39 MPa | | combined about 74 MPa |

All are below mild-steel yield (about 250 MPa), so the latch **works with the present geometry**; no part changes. The margin that shrank is the spoke bending (59 MPa) and the torque at the module (4.7 N.m against an assumed 10). The tool-side latch carries only the tool and payload moment (about 0.5 kN stud load, section 12), not the 5.3 kN, so its figures stand.

### Weak points

1. The 5.3 kN is the full-reach, 50 kg case with the hooks holding the car; at a station pick-up (840 N.m) tension is 3.2 kN.
2. Wedge preload is still nominal (section 7, weak point 1); a 0.1 mm interference taken up elastically is assumed.
3. Spoke bending is hand-calculated for a straight beam; the real spoke has holes (posts, contacts) near the root.
4. Latch torque rests on the assumed module (10 N.m, section 21).

## 24. The axis module and its motor sized (2026-12-11)

The 100 x 80 x 80 envelope of sections 9 to 22 has now been sized as a real module; `MODULE.md` has the design, `MOTOR.md` the motor inside it, `cadquery/axis_module.py` and `tools/motor_size.py` reproduce the figures. In short: a 24 V shunt motor (20 W at the shaft, 6000 rpm, d73 x 69, 1.3 kg), a slip clutch on the fast shaft, a 6-segment pulse ring and a three-stage planetary train of 216:1, all in a case of **125 x 80 x 80 and 3.0 kg**, with the output shaft d15 on the centre of one 80 x 80 end face. **Rated 5.4 N.m at 25 rpm, peak 10.4 N.m for 30 s.** The spec's ratchet stepper is replaced (a ratchet gives about 5 W; the arm needs 14 W): see MODULE.md section 1. **Please confirm.** The first sizing (earlier today) assumed a d44 x 47 motor and 100 mm; a wound field needs the larger frame, because the field coil sets the size.

| Use | Needs (N.m) | Percent of rated | Time for a typical move |
|---|---|---|---|
| Lift screw (500 mm) | 4.2 | 77 | 300 s |
| Boom screw (320 mm) | 0.2 | 4 | 288 s (a step-up in the chain would make it 3 to 10 times faster) |
| Wrist roll (360 degrees) | 0.8 | 15 | 9 s |
| Dock and tool latch screws | 4.7 | 86 | 20 s |
| Turntable (180 degrees) | 10.4 (2.8) | 191, peak | 16 s |
| Rail car (1.5 m) | 2.4 | 44 | 25 s |
| Gripper and spreaders (4) | 1.0 | 18 | 20 s |
| Nut driver | 3.3 | 61 | 50 s |
| Key turner | 3.0 | 55 | 5 s |

Effects on earlier sections:

- **Latch drive (sections 7, 12, 21, 23)** is at 86 percent of the rated torque: it works, with little margin; any rise of the stud tension above 5.3 kN needs the module's peak (10.4 N.m) or a lower-ratio screw.
- **Turntable (section 20)** is the only use above rated (10.4 N.m at the worst friction), within the peak for 16 s; the 16-tooth module pinion at 164 MPa is still the weakest gear, not the module.
- **Mass.** A real module is about 3.0 kg, against 5 kg of steel in every envelope. Sections 11 to 22 therefore overstate the mass by 2 kg per instance (13 instances, about 26 kg; about 14 kg of it on the arm above the dock): the stud tension (5.3 kN), the car's overturning factors (1.6, 1.5, 1.15) and the latch figures are all on the safe side, so nothing is redone.
- **Speed.** The arm axes run at 25 rpm of the module shaft: the lift 1.7 mm/s, the boom screw 1.1 mm/s, the car 59 mm/s. A full lift stroke takes 5 minutes and a full boom stroke 4.8.
- **Torque limit** of the nut driver and key turner (sections 17, 18): there is now a device (the clutch, set by coil current); its calibration is not designed.
- **Resolution.** Pulse step 0.0031 mm (lift), 0.0021 mm (boom screw), 0.071 degrees (roll), 0.022 degrees (turntable, 0.36 mm at 930 mm), 0.11 mm (car).
- **Power.** The module draws 1.4 A at 24 V (34 W) plus the clutch coil; the contacts (5 A per circuit, section 13) carry it. The arm bus is therefore 24 V; the main drive motor is 110 V (MOTOR.md): the converter is G21.

### Mounts that no longer match the module

The real module is 25 mm longer than the envelope in every place, and its shaft is on the centre of an 80 x 80 end face along the length. Of the thirteen instances:

| Shaft position as drawn matches (only the length changes) | Needs more than the length |
|---|---|
| Gripper and spreaders (4 tools), key turner, rail car, boom (shift the module 5 mm in y: the stub is 5 off the envelope centre) | **Lift** (shaft at the middle of the bottom face: module turned upright, 125 tall, 45 more height); **wrist roll** (same, shaft 4.5 off); **nut driver** (shaft 35 from the end of the top face, so turned upright and 45 lower); **dock and tool latch** (stub at z 12 while the module centre is at z 40: 28 mm below the hub underside, where the dock plate is); **turntable** (shaft vertical at x 177, 9 off a side; upright it would overlap the 40-tooth wheel and the pinion shaft at x 135) |

All thirteen are the next change, one at a time with the swing checks (the first six are the harder ones). Nothing was moved in this step. (Done in section 25, except the turntable.)

### Weak points

1. The module is a hand-sized design: the length of 125 rests on the motor's assumed magnetics (MOTOR.md section 5); a motor 10 mm longer breaks every mount again.
2. The ratchet stepper is replaced, subject to confirmation.
3. Pulse counting at 600 per second needs the magnetic pulse counters of the controller (G1); at 50 per second the turntable step is 4.3 mm at 930 mm.
4. The torque of the gripper screw (1.0 N.m) and of the key (3 N.m) are still guesses.
5. Nothing in the arm yet has an end-of-travel switch (section 9, weak point 3): the module does not provide one.

## 25. Refit to the real module (2026-12-12)

Joshua confirmed the motor and pulse counter in place of the ratchet (2026-12-11). Each mount was moved to the 125 x 80 x 80 module of section 24, with `cadquery/modenv.py` (`mod_box(face_centre, direction)`) as the one definition of the box: shaft on the centre of an 80 x 80 end face, pointing along the stated axis.

| Mount | What changed | Result |
|---|---|---|
| Gripper and the four spreader/gripper tools | module 25 longer along x (x 205 to 330) | no overlaps; lifts and jaws unchanged |
| Key turner | module x -215 to -90 | no overlaps |
| Nut driver | the module is 80 wide, so the one at x 153 hit the spindle at x 105. Gear centre distance 48 to 57: wheel 54 teeth (`drv2_wheel`), pinion 22 (`drv2_pinion`), module 1.5, ratio 2.45 (was 3); pocket cut 6 wider in y. Module output at x 162 | no overlaps, wheel to body 1.0; 4.2 N.m at the module (61 percent of rated rose to about 77) |
| Dock latch, tool latch | module behind the stub, 28 off its centre in z (z -28 to 52 above the seat); posts unchanged | no overlaps at the dock or the coupling; the module bottom is 2 mm above the dock plate |
| Lift screw | module upright on its four posts, shaft down at the screw (x -60); 45 taller (top at z 975) | `arm.py` clean at all lifts |
| Boom screw | module 25 longer in x, shaft at y -175. It hit the carriage corner by 5 mm, so the last gear is 35 teeth (`bm35`, was `bm30`); ratio screw to module 1.75 (was 1.5), boom time 288 s to 247 s, boom load 0.2 to 0.23 N.m | clean |
| Wrist roll | module upright on the bracket, shaft down at y 97.5; the bracket flange is thinned from 12 to 6 so the module (y from 57.5) clears it | clean |
| Rail car | module x 120 to 245, shaft at y 362 | no overlaps |
| **Turntable** | redone as a worm drive (below) | no overlaps |

`arm.py` (8 poses), `stations.py`, `stands.py` (6 tools), `car.py`, `coupling.py`: no overlaps. Changed part types: `drv_body` (plan and specification), `mod_bracket`; variants `gear_fixed` drv2_wheel, drv2_pinion, bm35 (drv_wheel, bm30 removed), each with a verified plan.

### Turntable drive redone as a worm drive (Joshua chose it, 2026-12-11)

The old two-stage spur drive (section 20) cannot take the real module: the wheel on the pinion shaft can be at most 35 in radius (the drum is above it), the 80-wide module must stand at least 160 out (its height crosses the table's ring gear), so a spur stage there has a ratio of about 1, not 2.5. The drive is now a worm on a long shaft from the module.

- **Layout** (`turndrive.py`). A 4-start worm (od 35, root 24, lead 31.416, lead angle 18.4 degrees, right hand) on a shaft along y at x 127.5, z 80, meshing the table's ring gear (module 2.5, 90 teeth, centre distance 127.5, ratio 22.5; before 12.5). The shaft runs in two bronze-bushed blocks (`col_bush` tt_top) either side of the worm, shoulders d24 against the block faces take the thrust (with bronze washers, stock). A keyed sleeve couples its end to the module shaft. The module stands on a wing of the frame past the +x spoke edge (y 80 to 205, x 87.5 to 167.5, z 40 to 120), its shaft pointing -y. All stays outside radius 116 about the table axis below the deck.
- **Part types.** New: `tt_worm`, `tt_block`, `tt_coupling`. Rewritten: `tt_frame` (a 10 thick plate, 2.5 kg, was a block with a post and top arm). Removed: `tt_shaft`, `gear_fixed` tt_pinion and drv_pinion, `col_bush` tt_low. The arm was then 59 part types (57 + 3 - 1); 64 after the brake and wheel below. All verify against their plans (the thread is called out in the spec, as for the chuck worm; the drawn worm is the root cylinder).
- **Checks** (`turndrive.py`, `stations.py`, `swing.py`). No overlaps; worm root to the ring gear tip circle 0.5; blocks to table 1.2 and to the deck 0.9; module to table 4.2, to drum 18.6, to deck 3.6; frame to drum 54. Drive mass 9.4 kg with the module as steel (before 9.7).
- **Performance** (hand calculation). Efficiency at mu 0.1: 0.75. With the module's peak of 10.4 N.m the table gets about 175 N.m (needed: 35 to 130); at light preload 35 N.m needs 2.1 N.m at the module (39 percent of rated); at the heavy 130 N.m, 7.8 N.m (144 percent, peak). Table speed 1.1 rpm: 180 degrees take 27 s (before 16 s). Pulse step 0.012 degrees, 0.2 mm at 930 mm (before 0.36). Thrust on the shoulders at 175 N.m: 1.55 kN on a 275 mm2 washer face, 5.6 MPa. The worm is not self-locking (lead angle 18.4 degrees against a friction angle of 5.7), so with the motor off the table is held only by its own friction (35 N.m).

### Brake, wheel and hob (2026-12-12)

- **Wheel.** `turn_table` is now a d200 steel disc; the worm wheel is a separate phosphor-bronze rim `turn_rim` (90 teeth, transverse module 2.5, helix 18.4 degrees right hand, 30 wide, bore 200, shrunk on and pinned). Bronze against the hardened worm is what the efficiency 0.75 assumed; a steel wheel would have galled. `lib/gear.py` gained `helical()`, and `verify_plan.py` the op `HELGEAR`. The throat is not drawn: the hob makes it.
- **Hob.** `tt_hob`: carbon tool steel, d36 x 40, 4-start thread (lead 31.416, as the worm but 1 mm larger in od), 4 axial gashes, hardened after cutting. It is not relieved (no relieving attachment in the shop): it cuts by scraping, acceptable for bronze at 1 rev per minute. The rim is cut on the milling attachment with the dividing head and the table swivelled 18.4 degrees, hob and rim at centre distance 127.5.
- **Brake.** The worm shaft is 130 long (was 100) and carries a keyed drum `tt_drum` (d40 x 20) behind block A. A spring-set steel band `tt_band` (1.5 thick, 20 wide, friction lining stock) clamps it; the band lug is bolted to `tt_bpost` on a rear foot of the frame (x 112..170, y -95..-45). A stock spring and bolt pull the two ears together (set when the power is off); an electromagnet pushing a wedge between the ears releases it (the magnet is not drawn: same family as the clutch coils, G16). Hand calculation: holding the table against 130 N.m at the table (the heavy friction case) needs 3.9 N.m at the worm (reverse efficiency 0.68); band tension 150 N over 340 degrees of wrap at mu 0.3 gives 5.3 N.m, margin 1.4.
- **Part types.** New: `turn_rim`, `tt_hob`, `tt_drum`, `tt_band`, `tt_bpost`. Changed: `turn_table` (disc), `tt_worm` (130 long, two keyseats), `tt_frame` (rear foot). The arm is now 64 part types here and 66 with the car stops below. Plans verify for all except `tt_band` (a rolled and brazed strip: the plan system has no ROLL or BRAZE; the plan is in `plans/` only).
- **Checks.** `turndrive.py`: no overlaps; worm root to rim tip circle 0.5; blocks to rim 0.9; band to drum 0.1; drum to post 9.6; module to rim 3.6.

### Rail car stops and joint (2026-12-12)

Two new part types: `car_stop` (60 x 40 x 100 block on the bench, four used, trip faces at y_d -500 and 960 for each side frame) and `car_fish` (200 x 60 x 10 fishplate, one per rail joint, joins the 1500 rails when the track is extended). Both verify. With the stops the car's centre can travel y_d -180 to 640 (the frame ends 320 from the car centre); the stops are outside the tool-stand feet (the first position, -580 to -540, hit a stand foot, 7800 mm3). The stops are bench blocks only: the trip contact beside them is not designed (INTERFACE.md section 2). The arm is now 66 part types. `stations.py`, `car.py`, `stands.py` and `swing.py pickups` show no overlaps.

### Module mounting rule

`MODULE.md` now defines the mounting: four M5 through-bolts along the 125 length at the case corners (70 x 70 square). Not drawn in `axis_module.py` yet. `INTERFACE.md` lists what the controller must drive, sense and run for the arm, car and lathe (for the computer design).

### Totals with the real module (`tools/totals.py`)

Every module box drawn as steel (6.3 kg) is replaced by 3.0 kg. The 2026-12-11 figures (modules as 5 kg, section 21 and 22) are superseded:

| Case | Arm on the dock | Moment about the table axis | Stud tension | Latch screw torque | Car restoring / overturning (factor) |
|---|---|---|---|---|---|
| Station pick-up, 44 kg at R 720 | 234 kg | 808 N.m | 3.09 kN | 2.7 N.m | 1.38 / 0.81 kN.m (1.71) |
| Disc at the chuck, 37.5 kg at R 830 | 237 kg | 908 N.m | 3.73 kN | 3.3 N.m | 1.39 / 0.91 (1.53) |
| Full reach, 50 kg at R 930 | 234 kg | 1111 N.m | 5.11 kN | 4.5 N.m | 1.38 / 1.11 (1.24) |

The car, dock plate and rail conductor weigh 127 kg; rails carry 3.5 kN. The full-reach stud tension is 5.11 kN (was 5.3), the latch torque 4.5 N.m (84 percent of the module's rated 5.4; was 4.7, 86 percent), and the full-reach stability factor 1.24 (was 1.15). The hooks are still needed at full reach: the factor is weight alone and is above 1 only because the module is lighter than first assumed.

### Weak points of the worm drive (G25)

1. **Throat and hob not proven.** The hob is unrelieved and its thread is cut as the worm's; the throated mesh of hob, rim and worm has not been checked beyond the geometry above. The bronze rim is shrunk on, with dowels not drawn; the shrink allowance (0.03 to 0.06) is a first guess for a 100 mm bore.
2. **Brake release is not drawn.** The wedge, its electromagnet and its power are open; if the magnet fails the table is held (fail safe). Band lining wear and spring force are not set.
3. **Overhung thrust.** The blocks carry 1.55 kN each way through bronze washers and a d24 shoulder; no lubrication path.
4. **Module on a cantilever wing** 135 past the spoke edge; plate 10 thick, bending small (4 N.m) but the wing has no bolts to the spoke beyond the web.
5. **Slower swing** (27 s for 180 degrees).
6. **The band plan is not machine-checkable** (rolling and brazing are not operations of the plan system).

## Chip brush tool (README step 57, 2026-12-14)

Swarf option 2 (Joshua): a tool that sweeps chips between jobs. `brush_body` is the key body with a 100 deep lower block and no bush bore or shaft (two M10 taps in its bottom); `brush_head` is a 90 x 70 hog-bristle block (stock wire-set brush, 6 mm steel base, tips 156 below the tool seat plane) held by two M10 screws (not drawn). No module, no contacts used (the four contact posts are the standard tool half). Stand `brush` (key plate, post variant `brush` 140 long, plate top 163.5 below the tool seat) at turntable 70, radius 900 on the arc, pick-up: ext 290, lift 74, no overlaps (`swing.py pickups only brush`). Weight 16.8 kg with the bristles as steel.

Sweep reach (`swing.py brush`, saddle parked at the head end zc -158, tailstock at tip -640, steady at -700): the head has to be 2 mm or more into the bristles at the bench, which needs the lowest lift (6.5 mm spare); bar tops (tips at y -120) at lift 174 and the bench at the pan's low edge (head centre x -145, tips at -240, lift 54.5) are clean along z -400, ext 95 to 240. Not reachable: the cross slide, saddle top and bench within about 200 mm of the saddle in z (the 250 long tool body would hit the cross slide at x -110), the bench where the head would need x > -115 beneath the bars (the pan low edge and bar clash), the top of the turret (the tower's index and clamp modules are in the way; the head hits them), the bench by the pickup worm at z -80 (the wrist hits the headstock), anything within 610 of the dock axis (the boom's shortest reach), and the headstock end beyond z 166 unless the car moves. So the saddle must be parked at the far end for each sweep of the near end, the cross slide stays free of the way brushing (wipers only), and the turret Vee coupling is not brushed (open). Chips fall from the pan's low edge (x -95) onto the bench where the brush can sweep them at x -190 to -100; where they are swept to (a bin) is not designed.

Chip bin (README step 58): `chip_bin`, a 100 x 70 x 70 sheet-steel tray on the bench at x -200..-100, z -745..-675, open on the +z side. The brush pushes chips along the strip x -194..-104 toward -z and into it (head centre x -149, tips at y -238): clean at z -690 and -705, ext about 300 of 320. The steady rest must not be parked at z -700 and the tailstock must be at the head end. Emptying the bin is open.

Chuck loading (README step 59, `chuck_load.py`): long cradle, bar d95 x 370, work end to the chuck body face (z -42), work centre z -228; turntable -166.9, ext 129, roll -13.1, lift 196. The saddle must be parked at about zc -480 or further, the cross slide retracted (c = 60), and the cradle never centred on the chuck (its lips would meet the detent coil at x 86 to 127, z -30 to 62). Disc loading and unloading are open.


## Turntable brake: band re-derived and release designed by hand (2026-12-15, README step 74)

Hand calculation; nothing drawn (wedge, magnet bracket and spring are specified here, not modelled).

**Band torque, re-derived.** The band is fixed to the post at the lug on the bottom of the drum; the two ears at the top are pulled together by one spring at 150 N. So each half of the band is a capstan: one end fixed at the lug, the other pulled by the spring. With 170 degrees of wrap per half and mu 0.3 (e^(mu theta) = 2.435) one half carries (2.435 - 1) x 150 N x 20 mm = 4.31 N.m and the other (1 - 1/2.435) x 150 x 20 = 1.77 N.m, the same for either direction of turning: **6.07 N.m**, against 3.93 N.m needed to hold 130 N.m at the table (22.5:1, reverse efficiency 0.68): margin **1.55** (the earlier text gave 5.3 and 1.4; same order, the earlier derivation is not reproducible, this one is). The 4-start worm is not self-locking, so the table is held by the brake whenever power is off or the axis is idle.

**What the release has to do.** Drum d40, band id 40.2: the band touches the drum when its gap has closed by pi x 0.2 = **0.63 mm** from the drawn 6 mm slot, so the release only has to open the ears by 0.63 mm from the clamped state. A wedge between the ears does this.

**Wedge.** Steel, enters from the -y face of the band (the slot is open there) along y, tip 4.8 thick, tapering at 10 degrees on each flank over 3.4 mm to 6.0, then parallel. Steel on oiled steel mu 0.1 (friction angle 5.7 degrees). Push to open: 2 F tan(10 + 5.7 degrees) = 86 N (F = 153 N, the spring having taken another 3 N from 0.63 mm of extra compression); the wedge is NOT self-locking (10 degrees against 5.7), and the spring pushes it back out with 2 F tan(10 - 5.7 degrees) = **23 N**, so the return spring on the magnet must give more than 23 N, say 30 N; with 3.4 mm of taper plus the 4 mm to engage, 8 mm of stroke is plenty.

**Spring:** a rate under 5 N/mm keeps the band tension within 2 percent when the lining wears 0.1 mm (the ears then close by 0.6 mm): stock compression spring, free length 60, about 30 mm compressed for 150 N (rate 5 N/mm).

**Magnet.** The chuck detent magnet family does it: the same cup, coil, disc and plunger (`detent_cup`, `detent_coil`, `detent_disc`, `detent_plunger`) with the economiser brush (CLUTCH.md; 9.3 A pull-in, 1.2 A hold): about 170 N ideal at 8 mm against 86 N needed, a factor of 2. The coil holds 28 W as long as the brake is open, that is for the whole of a swing (up to 27 s for 180 degrees), which the coil takes continuously (28 W is well under the 223 W that heats it 100 K in 60 s: the hold dissipation raises it by about 15 K a minute against its surface cooling; not checked more closely). Power failure: the coil drops, the spring pushes the wedge out, the band closes: fail safe.

**Placement (drawn in step 75, `brake_release.py`):** plunger axis along y at x 127.5, z 107 (the ears' mid height, 80 + 27), entering from y -70; the cup, which is 92 across, must stand at y -105 or further out (at y -72 and x 81 it would cut the rim's tooth tips at radius 115); it needs a bracket from the frame foot (the frame ends at y -95), and its axis must not sweep the boom's lowest parts. The wedge itself and the bracket are the work still to do.

**Drawn (README step 75):** plunger axis along y at x 127.5, z 108 (the ears are z 102..114), wedge end at y -47 released and 8 mm out braked; `brk_plunger` is forked (6 wide slot) to pass the ears' spring bolt; `brk_stand` (x 90..165, y -117..-80, z 40..94) carries the wide detent bracket bolt-face down; cup out at y -105 or further, 28.9 mm from the table rim; no overlaps in either state; 1.6 kg for stand, bracket and plunger.

**Chip bin (README step 80, 2026-12-15):** the bin is now 150 x 120 x 160 (x -250..-100, z -835..-675), emptied by hand at lockout; the brush pushes chips along the same strip and the sweep poses are unchanged (bin pose tips at y -238, the floor top). Surfaces the brush cannot reach are cleaned by hand at lockout.

## 26. Arm and car details closed by hand (2026-12-18, README step 100)

Hand checks and specifications; nothing new is drawn except where said. Every number is an estimate.

**26.1 Worm wheel strength (turntable rim, phosphor bronze, 90 teeth, transverse module 2.5, helix 18.4, 30 wide).** Normal module 2.37, pitch radius 112.5 mm, form factor about 0.14 for the 105 virtual teeth. Tooth force and Lewis stress with one tooth taking the whole load, and with two sharing it (the throated mesh carries about two):

| Wheel torque | Where it comes from | Tangential force | One tooth | Two teeth |
|---|---|---|---|---|
| 35 N.m | light preload friction | 311 N | 31 MPa | 16 MPa |
| 91 N.m | module at its rated 5.4 N.m, efficiency 0.75 | 809 N | 81 MPa | 41 MPa |
| 130 N.m | heavy friction (section 8) | 1156 N | 116 MPa | 58 MPa |
| 175 N.m | module at its 10.4 N.m peak | 1556 N | 156 MPa | 78 MPa |

Phosphor bronze takes about 70 to 100 MPa in static bending, so the peak case (175 N.m) is marginal even with two teeth sharing, and the heavy-friction case (130 N.m) is only just inside it. **Decision: the turntable module's clutch is set to its rated 5.4 N.m (wheel torque 91 N.m at most).** The table then stalls if its friction ever exceeds 91 N.m; section 8's 35 N.m preload target is the design value, so the heavy end of the old range (130 N.m) must be avoided by setting the preload, not by a stronger drive. Section 25's "175 N.m available" is withdrawn.

**26.2 Rim shrink fit (corrects section 25, weak point 1).** The old text called the fit "a first guess for a 100 mm bore": the bore is **200 mm** (the rim sits on the d200 disc), and the rim wall under its tooth roots (d219) is only 9.5 mm. Lame's equations, bronze rim (E 105 GPa) on a solid steel disc (E 200 GPa), friction 0.15 on a 30 mm face:

| Diametral interference | Contact pressure | Rim hoop stress at the bore | Slip torque |
|---|---|---|---|
| 0.03 mm | 1.3 MPa | 15 MPa | 380 N.m |
| 0.05 mm | 2.2 MPa | 25 MPa | 630 N.m |
| 0.08 mm | 3.6 MPa | 40 MPa | 1010 N.m |

**Specification: the existing plans stand (disc od 200 +0.06/+0.03, rim bore 200 -0.03/-0.06), an interference of 0.06 to 0.12 mm, not the 0.03 to 0.08 of the table above:** at 0.12 mm the contact pressure is 5.4 MPa and the rim's hoop stress 59 MPa (bronze yields above 150), and the slip torque is 760 to 1500 N.m, at least 8 times the 91 N.m limit of 26.1. Assembly: heat the rim in oil to about 100 degrees above the disc (200 mm times 18e-6 per K times 100 K is 0.36 mm of bore growth, 0.3 mm of clearance), slide it on and let it cool. Dowels (the part has none drawn): four d6 steel dowels reamed across the joint, 90 degrees apart, half in the rim and half in the disc: at 91 N.m the force on each is 91 / (0.1 x 4) = 230 N, bearing 230 / (6 x 15) = 2.6 MPa. The four dowels are drawn since 2026-12-19 (`rim_dowel`, README step 101).

**26.3 Hob and throat (answers weak point 1 of section 25 as far as hand checks go).** The worm's pitch diameter is 30 (od 35, root 24, lead 31.416, 4 starts: tan(lead angle) = 31.416 / (pi x 30) = 0.3333, 18.43 degrees, equal to the rim's 18.4 degree helix). The rim is cut at the worm's centre distance 127.5 = (225 + 30) / 2. The hob is d36: its tip circle is 1 mm over the worm's, so the rim root cut is 127.5 - 18 = 109.5 radius, d219.0, against the nominal 218.75 (0.125 mm deeper), which gives the worm tip 0.25 mm of radial clearance. These numbers are consistent. **What cannot be shown by hand:** the rim is cut by indexing (the dividing head), not by generating (the rim turns with the hob in a hobbing machine), so each tooth space is the hob's thread section plunged to depth, not the envelope of the thread. Contact with the worm will start as short lines and run in; a bronze rim and hardened worm with abrasive paste (stock) for the first hours is the remedy, and the 26.1 stress figures should be read with the worse (one-tooth) column until the mesh is run in. Not provable without cutting one.

**26.4 Bench and rail loading (answers the open dock support item).** The rails are 60 x 15 flat bars bolted every 250 mm onto the bench, on which the car carries 3.5 kN (arm, car, dock plate). At full reach the worst wheel load is about 1.7 kN (section 22: 0.9 kN at rest plus the overturning moment 1.11 kN.m over the 0.78 m wheel track, shared by two wheels, plus the 50 kg payload). That is spread by the 60 mm rail: about 0.35 MPa on a bench top under a 60 x 80 mm patch, and the rail is laid flat, so it does not bend between bolts. **Bench requirement (to state, since the bench is not designed): a rigid top (steel plate, cast iron or 40 mm hardwood on a frame) that takes 3.5 kN, rails flat to 0.3 mm over 1.5 m, and bolt holes tapped M8 at 250 pitch.** No design change.

**26.5 Limit and home contacts (decided; contacts are stock, not drawn).** Each arm axis gets one home contact and no end contact: a spring-bronze leaf on a fibre mount (the lathe's `limit_collar` and `limit_leaf` family, README step 48), closed by a trip on the moving part; the far end is reached by count and the module's slip clutch protects it, as for the lathe shifters.

| Axis | Contact | Mounted on | Tripped by | Wire |
|---|---|---|---|---|
| Lift | bottom home | column base | carriage nut at its lowest point | circuit S |
| Boom | retracted home | boom tube root | ram | circuit S |
| Wrist roll | roll zero | roll bracket (`mod_bracket`) | pin on the wrist arm | circuit S |
| Turntable | home | frame (`tt_frame`) | plug on the rim of the disc | direct wire, frame earth return |
| Car | two ends | `car_stop` blocks (bench) | car frame end | direct wire, rail and bench earth return |
| Dock seated | one | dock hook | car tie | direct wire |

The lift, boom and roll contacts all ride on the moving structure, so they are wired in parallel onto circuit S (the spare carrier, section 13); only one axis moves at a time, so the controller reads any closure as belonging to the axis it is driving. S is therefore not free for latch sensing while an axis moves (latch sensing happens at standstill). Turntable, car and dock contacts are on the stationary side and go directly to the controller. Total eight contacts, eight wires. **Drawn since README step 106: the two car end contacts** (`trip_leaf` 0.5 mm bronze on `trip_fibre` 1.5 mm, in a pocket of the right-hand `car_stop:front` and `car_stop:back`, shown pressed flush against the car frame end; M3 screw and wire are stock). **The turntable home contact is drawn too (README step 107):** a brass pin (`home_pin`, d6, 8 above the rim top at r 105, angle 180) runs under a bronze leaf (`trip_leaf` short on `trip_fibre` short) hung under the arm of `home_post`, which bolts to the deck edge with two M6 (taps not drawn); the post stays 2 mm off the rim teeth and 1 mm off the drum. **The dock-seated contact is drawn too (README step 108), with a correction:** the table above says the car tie trips it, but the dock hooks are 400 mm from the ties; it is tripped by the wheel tread instead: a bronze leaf on a fibre strip in a pocket under the arm of the hook at y_d -290 (`park_hook:contact`), 0.5 mm clear of the tread when flat, bowed onto it by its own spring when the car is parked under the hook (within about 15 mm of the dock position, which also checks the parking). Return through wheel, axle, frame and rail. **The lift, boom and roll home contacts are drawn too (README step 109):** a fibre stud (`home_stud`, d12 x 29) with a short bronze leaf on its end stands on the column base (carriage underside trips it at lift 0) and on the boom flange (the ram foot trips it at ext 0), each 0.5 mm clear of the moving part when the leaf is flat; for the roll, a d6 pin (`home_pin:roll`) in a new blind hole in the wrist head (r 65, angle 90) passes 0.5 mm under a leaf on a fibre strip hung under the roll module bracket, so roll zero is the angle where the pin is under the bracket. All eight arm contacts are now drawn.

**26.6 Other wires.** The wires from the tool coupling channel to the wrist pin bore: four d1.0 conductors, about 0.35 m (P1, P2, E, S), through the pin's centre bore into the collector. The wires of the car: from the track shoe under the middle tie to the dock posts' lower ends and to the car's module, four conductors; shoe to module about 0.8 m, shoe to dock posts about 1.0 m, fixed to the car frame with clips (no flexing, the shoe is on the car). **Drawn in README step 111:** four conductors from the shoe's brush leads (pitch 9, x 185.5 to 212.5, an assumption) to the four dock post lower ends, 0.24 to 0.30 m each (1.09 m in all; the 1.0 m per wire above was generous), routed out of the shoe's -y side, up the side of the middle tie and over its top between the tie and the plate, and four to the module's -y face, 0.31 m each (1.23 m); the routes are collision free (a search over assignments and heights), clips and terminals are stock and not drawn. A cover over the track conductor: a 2 mm fibre strip laid over the bars either side of the shoe's path is not fitted (the shoe runs in the groove; the strip is hard rubber and safety guards are out of scope in World 1890 A). **Cone spigot wires (lathe):** corrected in README step 110: there are two stations (in and out), not four, so four d1.0 wires, one per insulated cone, each from an M4 lug screwed radially into the spigot (side tap 3 mm above its end) along a groove in the plate underside to a fibre terminal strip (`stn_strip`) on the bench beside the plate's -x edge, about 0.1 m each; return through the grounded pad and plate. The runs from the strips to the controller (the earlier 1.5 m and 12 m) are outside this design. The dock plate carries no cradle seat (the arm base seats on it by the latch), so no dock cradle contacts are needed: closed.

**26.7 Module brackets (taps drawn in README step 112).** The mounting rule of MODULE.md stands: four M5 through-bolts on the 70 x 70 square, bolt heads and washers on the end plates, the output shaft's pilot is the bracket's bore. The wrist roll already has its bracket (`mod_bracket`). The nut driver, key turner and car use the same bracket pattern: an 8 mm steel plate with four d5.5 holes on the 70 square and a d28 bore for the shaft pilot, welded or bolted to the host (gripper beam, spreader beam, car frame end); the car's bracket is drawn since README step 101 (`car_mbracket`, an L of two 8 mm plates, d5.5 on the 70 square and two d9 for M8 into the frame end); the nut driver and key turner brackets are specified here, not drawn, because their loads are small (the key turner 3 N.m at its shaft, the car module 2.4 N.m, the driver 4.2 N.m), and the module is still an envelope in the drawings.

**26.8 Latch drive.** At the full-reach case the latch screw torque is 4.5 N.m, 84 percent of the module's rated 5.4. The margin of 16 percent is thin for a worn screw (friction 0.15 instead of 0.1 raises the torque about 20 percent, to 5.4 N.m: the rating). The clutch is set to 5.4 N.m and the arm is not to carry more than 45 kg at full reach (4.1 N.m at 45 kg, 76 percent). Accepted, as a stated load limit.

## Gripper on the bar itself (README step 119, 2026-12-21)

The bar gripper no longer lifts a cradle. `grip_jaw:barpad` closes a 120 degree V pad on the d95 bar (and, at s -14.4, on the d70 turned part) at its centre while the bar lies in the station vees or sits in the chuck; the cradle plate and vees stay on the station. The pad is the pipe grip of the disc gripper scaled to the bar: leg face at 40 + s, pad 70 high, bar axis 70 below the body bottom (22.5 clear). No new part type (a `grip_jaw` variant). The gripper screw's thread zone is 25 to 164 from the centre (was 65). The grip is by friction: for the 20.6 kg bar the estimate is 0.67 kN per jaw at friction 0.15 (no margin) and 1.35 kN with a factor 2, about 2.8 N.m at the screw (estimates, by hand), against the 1.0 N.m guessed in the open list. Checks: `gripper.check_pad()`, `stands.check('gripper_bar')`, `swing.py pickups only gripper_bar`, and `animate.py --exact 2` (no clash in the whole load, turn and unload cycle).

Serrated pads (README step 120, Joshua's choice over a higher clamp force): 34 V grooves on the pad faces, friction taken as 0.4 (assumed); the estimate becomes about 0.5 kN per jaw, about 1.0 N.m at the screw, for a factor 2, so the 1.0 N.m guess stands.
