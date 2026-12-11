# Transfer arm: requirements and first concept (v1.5, 2026-12-11, for review)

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

Two new part types, each with specification, plan and checkable plan (verified): `drv_body` and `drv_spindle`. Three variants of existing types were added, each with a verified plan through `part:variant`: `gear_fixed` drv_wheel (48 teeth, module 1.5, bore 24, key 6) and drv_pinion (16 teeth, bore 10, key 3), and `col_bush` drive (OD30, ID24, 20 long). The arm is now 42 part types. `driver.py` assembles the tool; `arm.tool(variant="driver")` and `swing.py drivers` place it.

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
4. **Wheel and pinion axial position** (6 mm of play, stock washers) and the 0.08 backlash are as modelled; gear alignment depends on the pocket centre distance (48 +-0.03).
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
