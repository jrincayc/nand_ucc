# World_1890-A lathe pilot: first pass (for review)

Spec: `LATHE_PILOT_SPEC.md` (v0.5). Samples: spindle, cross slide, lead screw
(`parts/`, `spec/`, `plans/`). Also `PARTS.md`, `MACHINES.md`, `FORMATS.md`, `MEASUREMENTS.md`.
Reproduce the counts with `python3 tools/measure.py`.

## Checks run (OpenSCAD 2021.01)

- Spindle and cross slide render as simple solids.
- Lead screw: renders at full length with 12 points per turn, and a 100 mm length with 48.
  Full length at 48 did not finish in about 10 minutes and was killed.
- Not checked: fits against mating parts (none exist yet), tolerances, tool access,
  stiffness, or whether the plans are workable in a shop. Plans were reviewed by hand only.

## What the samples suggest, tentatively

- Geometry: about 2,400 to 3,000 bits per part, against 1,000 assumed.
- Process plans: about 3,300 to 4,100 bits, against 1,170.
- Specifications (not priced in the estimate): about 1,700 to 2,100 bits.
- Draft part list: 101 types against about 60.

Do not extrapolate yet: three parts, probably more complex than average, written by hand
without any effort to share structure. The list is a brainstorm.

## Open design points

- All spindle dimensions are provisional until headstock, bearings and chuck exist.
- Chuck actuation that leaves the 26 mm bore clear is not designed.
- The lead-screw plan depends on a thread-trim slide that is not designed.
- The lapping nut and split sleeve need geometry and plans.
- Scraping and lapping assume a touch-guided manipulator that does not exist yet.

## CadQuery comparison (`cadquery/`, CadQuery 2.8.0)

Same three parts, dimensions and parameter names. Geometry bits per part: 2,728 vs 2,960
(each file alone), 2,242 vs 2,378 (combined). Including each shared library: 11,536 vs
11,384 for library plus three parts. No difference that matters at this sample size.

Check (`cd cadquery; python check.py`): spindle and cross slide volumes agree with OpenSCAD
within 0.1 %; the full lead screw is a valid single solid within 0.2 % of the analytic volume.
Volume and validity checks would not catch every misplaced feature.

## Second step: headstock and chuck (spec v0.6)

16 new part types and a revised spindle, in `cadquery/`. `cd cadquery; python assembly.py` checks
interference at three jaw openings. Expected overlaps only: preload nuts on the unmodelled thread,
and ring against worm (teeth are straight approximations of a 5.7 degree helix).

- Jaws: 12 to 60 mm (inner step), 56 to 104 mm (outer step). Chuck extends 68 mm beyond the spindle nose.
- Fixed: first-pass spindle's preload nut stopped on the journal shoulder.
- `parts/*.scad` and the OpenSCAD figures describe the first pass only.

Not checked: assembly order and access (reviewed by hand, partly), gripping force, whether the worm
holds under vibration, jaw repeatability, bearing heating and stiffness.

Open: bed interface, belt drive, detent solenoid, drive-key axis mounting, thin cam-ring wall
(under 1 mm), jaw grip surfaces and their bore-in-place procedure. The 0.02 mm target is unlikely
from this chuck on re-gripped work; plans should finish between centres or in one gripping.
Bearing blocks need 200 swing to bore in the lathe, so they are line-bored on the milling machine.

## Third step: cam ring, bed and carriage (spec v0.7)

`cd cadquery; python lathe.py` (several minutes) checks 48 screw-hole points and interference at
three carriage positions, three cross positions, half nut open and closed. The lead screw is a plain
20 mm envelope there. Expected overlaps only (preload nuts, worm teeth).

Fixed from earlier steps: cam ring walls (now at least 2 mm); lead screw could not reach the change
gears (drive shaft and coupling added); cross-slide channel too shallow for a nut (saddle rail now
carries a matching channel); way-bar bracket holes 5 mm off within this step.

Bed stiffness, rough hand figure: 500 N at mid-span of a 970 simply supported pair deflects about
0.02 mm. That is the whole accuracy allowance, ignoring torsion and joints.

Open: tool cannot yet reach the jaws (saddle stops 90 mm short of them, so the turret must overhang);
half-nut cam retention and actuator; axis-module mounts for carriage and cross screw; clutch between
change gears and axis drive; way wipers and chip guard; counterbores interrupt the sliding faces of
the way bars.

## Fourth step: turret and tool holders (spec v0.8)

View: `cd cadquery; python view.py` (`--help` for pose, station, cutaway, true thread, STEP, PNG).

Fixed from earlier steps: work over 80 mm would have hit the cross slide (centre height +20 mm);
a turret at the slide centre could not reach the axis (moved to x176 y-27 on the slide).

- Bit tip: from 50 past the axis to radius 80; reaches the jaw faces with the saddle at -158.
- Parting station: the idle boring holder overlaps a jaw by 1 mm at -158; limit that station to -159.
- Index only with the carriage clear: body and holders sweep radius 76, plus tool projections.
- Only the turning bit is modelled. Probe, parting blade and boring bar are not, so their
  clearances are unchecked; an idle probe or blade facing the chuck would limit approach.
- Not designed: index drive, clamp-nut drive, pin-lever actuator, lever motion check, thread-trim slide.

## Fifth step: expanded, checkable plans (all 46 parts)

`plans_x/` has an expanded plan for every part, with shared `RULES.md` and `FORMAT.md`.
`python tools/verify_plan.py [names]` subtracts each plan's cuts from its stock and compares with
the geometry. 45 parts match (within 1 mm3; the full run takes several minutes). The lead screw
was checked with its thread shortened from 520 to 24 mm, because the full-length comparison did
not finish in 9 minutes.

Found while writing the first three: the terse spindle plan left the middle of the bore at 25 mm
(geometry says 26), and the geometry lacked the centre-seat chamfers the plan relies on. Both fixed.

## Sixth step: locating lines (all 46 parts)

Every set-up (159) now has HOLD and LOCATE lines; blocks squared from raw stock use one shared
SQUARE rule. `RULES.md` grew from 3,672 to 6,144 bits.

| Expanded plans, 46 parts | bits per part |
|---|---|
| each file alone | 2,797 |
| compressed together | 1,220 |
| assumed in the spec | 1,170 |

The shared rules are extra. The LOCATE lines are written, not tried: no one has checked probe access.

Writing them showed set-ups that could not be done as written. Split into more set-ups (fixed):
turning or facing both ends in one holding (drive shaft, cross screw, detent plunger, chuck worm,
lead screw, half nut), drilling an end held between centres (turret post), turning a whole rim held
in a chuck (cam ring, half-nut cam). Still open:

- 22 plans squared a block "in a vise" as one set-up; it takes six holdings (now in RULES.md).
- Bearing bores: the plan bores one block with its cap; MACHINES.md says both blocks in one pass.
  Coaxiality is not assured by the plan.
- Screw brackets are line bored in the assembled bed: an assembly step, not a part step.
- Way bar ends are drilled with the 1040 bar upright; an ordinary drill press cannot take it.
- Chuck worm: a blind 5 square socket cannot be shaped without a relief.
- Spindle bore: drilling 170 from each end of a 330 blank held in the chuck needs, by a hand
  estimate, about 40 more saddle travel than there is. Drills and drill holding are not modelled.

## Seventh step: tailstock, centres, steady rest (spec v0.9, for review)

View: `cd cadquery; python view.py --tail --zc -450` or `--steady -300 --zc -440`.

- 15 new part types (`tail_*`, `head_centre`, `steady_*`). Geometry only: no spec or plans yet.
- **Bed bars lengthened 970 to 1040** to keep 45 cm between centres (head point z -29, tail -480).
- The tailstock barrel overhangs 185 or more from its base, so the saddle can pass under it. Its
  turret side is flat. It clamps under the bars outside the gap.
- Checked clear: work d34 and over at the tail end with the quill short; d24 and over with the
  quill extended 37 more (base moved back the same).
- Not clear: d20 near the tail centre. The lead screw cannot be threaded within 76 of that end
  as designed. Its plan also used a bed steady, which the saddle would hit; now a tail centre.
- Steady rest takes d20 to d95. The saddle must be wholly on the tailstock side (zc <= rest z - 130).
- Not designed: driver plate and dog, moving and clamping the tailstock and rest automatically,
  quill screw drive, loading work into the closed rest. No stiffness or alignment analysis.

## Eighth step: fixes (spec v0.10)

- Small diameters at the tail end: turning holder relieved 4 mm where the quill passes, bit cut to
  55 long (38 in the seat), screws moved. With the quill extended (205), d20 and its thread root
  clear at 40 from the end. At 16 from the end the holder and bit still touch. The bit now overhangs
  its seat 4 mm sideways; deflection and holding force are not analysed.
- Chuck worm: square socket replaced by a milled slot; drive key now has a tongue. The key must
  find the slot (turn under light spring pressure); not designed.
- Spindle bore: saddle travel 570 to 620 (tail screw bracket and its way-bar holes moved 20).
  Drills d16 shank projecting 185 from the boring holder, bore depth 165 from each end (was 170),
  steady 40 from the free end, tailstock lifted off. Clearances checked at start and full depth.
  Torque of a d26 drill on a screw-held 16 shank is NOT checked. At 620 travel only 25 of the half
  nut's 54 mm is on the thread. Lifting the tailstock off needs the transfer system (not designed).
- Bearing blocks: line bored together on the headstock base. Screw brackets: bored as parts from
  their own faces. Way bar ends: drilled with the bar flat, horizontal spindle (MACHINES.md).
- Squaring blocks: left as the shared SQUARE rule in RULES.md.
- The lead screw plan's support problem (steady hit the saddle) is covered by the tail centre.


## Ninth step: specs and plans for the tailstock, centres and steady rest

All 61 part types now have geometry, specification, terse plan and checkable plan. The 15 new
checkable plans match their geometry; `tail_screw` was checked with its thread shortened from 166
to 24, because the full comparison was killed at the time limit (as for the lead screw).

Design faults found while writing them, now fixed in the geometry:
- Tail base and steady base: screws inserted from below were blocked by the tongues (screw heads
  are not modelled, so the interference check did not see it). Screws moved inward.
- Tail body: the lock plug bore left no room for a thread for its screw. M12 entry added.

Not fixed:
- Both centres have 60 degree points and this lathe has no taper slide. The plans assume carriage
  and cross slide stepped together by the controller; nothing in the drive design yet allows
  coordinated motion (the half nut is driven through change gears).
- The headstock centre sits in the clearance bore (26 +0.5), so it is left soft and its point
  turned true in the spindle after each fitting.
- The steady frame (220 x 221) cannot swing on this lathe: its 110 bore needs the rotary mill with
  room for about 160 swing radius (MACHINES.md assumed 100).
- Quill nut is held by press fit alone. Steady pads are held only by their screws.

Bits per part type, compressed together (MEASUREMENTS.md):

| | 46 earlier parts | all 61 | assumed |
|---|---|---|---|
| geometry | 795 | 698 | 1,000 |
| checkable plan | 1,236 | 1,131 | 1,170 |

The shared plan rules (6,144 bits) and libraries (6,888 bits) are extra.

## Tenth step: thread gearbox (geometry only, for review)

`cd cadquery; python gearbox.py` (checks) or `python view.py --gearbox`.
Seven new part types; drive shaft lengthened to 566 with two clutch keyseats (plans updated).
No interference with the lathe in the one position drawn; centre distances match the teeth.
Not designed: gear collars (nothing locates the gears or shafts axially yet), clutch-to-gear drive
pins and wiring, lubrication, guard, bearing check. Gears need involute form cutters on the milling
machine. Spindle drive: see DRIVES.md (the first proposal was wrong).

## Eleventh step: spindle drive, gear location, gearbox foot (geometry only, for review)

`cd cadquery; python spindle_drive.py` (checks) or `python view.py --gearbox --drive`.

- Four new part types: gear spacer, gear collar, plate foot, drive plate.
- Gearbox: sleeves hold the gears endways, collar pairs locate the shafts, one foot under the outer
  plate. The two input-side shafts are 10 longer.
- Spindle drive: see DRIVES.md. Its jackshaft is 300 behind the spindle on the same bench.
- Checks cover interference at one carriage position, gear centres and ratios. Not checked: shaft
  deflection, bearing loads, belt grip on the motor pulley, assembly order.

## Twelfth step: specs and plans for the gearbox and drive parts

- 11 part types; all 72 designed types now have a spec, a plan and a checkable plan.
- New plan commands: `STOCK TUBE`, `GEAR`. `GEAR` uses the same tooth code as the geometry, so the
  check says nothing about whether the teeth are right.
- Only each script's default size has a plan; other sizes are assumed to follow it.
- Fixed: nothing held the idler gear on its stud. Stud tapped M6 for a screw and washer.
- Drill shank flat added to the shared rules and the other-machines list.

## Thirteenth step: cradles, stations and arm dock (for review)

`cd cadquery; python stations.py` (checks) or `python view.py --stations`.

- A receiving or output station is a plate with two 60 degree cones and a flat. A cradle seats on
  them (capture 6.5 mm each way) and carries work in two vee blocks. Long and short sizes.
- Vees take 8 to 95 bars; the short cradle takes a 230 x 45 disc standing.
- The dock is the same arrangement, larger, with a central stud for the arm to latch down on.
- 7 part types, each with spec, plan and checkable plan.
- Weak points: discs and off-centre loads tip easily (below); work is not held down in the vees or
  turned to a known angle; dock position is provisional and its support is not drawn; no arm exists
  to check reach; nothing senses that a cradle has seated; chips can lodge on the seats.
- Tipping: a standing 230 disc on the short cradle tips off its seats at about 9 degrees.

## Fourteenth step: thread pickup by shifting the lead screw (for review)

- New part: thrust sleeve. Changed: head screw bracket (tapped, pad screw), lead screw (head 60,
  total 640), coupling (pinned to screw, slides on shaft), drive shaft (546). Two more gear sizes.
- `python view.py --shift 2`. `lathe.py` checks interference at shifts -2, 0 and 2.
- Not designed: the pinion's shaft, motor mount and reduction. Space for a motor of about 56
  diameter below the coupling is ASSUMED to be enough.
- Weak points: pickup accuracy depends on the pad screw removing all play in an M30x1 thread, and
  on that thread being cut well; friction from the screw's thrust faces tries to turn the sleeve,
  held only by the pad drag and the stepper. Neither is analysed.

## Fifteenth step: arm-driven clamping and lift studs (for review)

- Decision (Joshua, 2026-12-09): the transfer arm moves the tailstock and steady rest, and they
  clamp anywhere along the bars (continuous clamping).
- New part: clamp bolt (M10, 12 square socket, driven from above by the arm's torque nut driver,
  about 10 N.m = 5 kN preload). Changed: clamp bar (steady variant), pull stud (frame and base
  variants), tail base (two M16 lift holes), steady base (width 270, clamp holes at x +-125),
  steady frame (two M16 lift holes). `lathe.py` has `arm_fittings()`; thread overlaps (bolts and
  studs in tapped holes) are filtered from the interference output.
- Needs from the arm: a spreader beam that latches two studs, a nut driver reaching bolts at
  x +-79 (tailstock) and +-125 (steady), and a way to find the bolts.
- Weak points: friction hold is only about 1.5 kN per tailstock (mu 0.15 assumed, not measured)
  against axial thrust; no sensing of clamp state; position found by touch; bolt thread length
  about 26 mm in the clamp bar not checked; steady-variant clamp bar plan not verified; no arm
  exists to test reach and accuracy.

## Sixteenth step: technology-gap register and arm requirements (for review)

- `TECH_GAPS.md`: 23 items not standard in 1890, ranked by likely impact on the bit estimate. Part-type counts in it are guesses.
- `ARM.md`: what the lathe asks of the transfer arm, reach from the dock (0.4 to 0.9 m), three concepts, and a first choice of cylindrical with first-pass loads. Nothing drawn yet.

## Seventeenth step: arm dock half and a new dock footprint (for review)

- New parts: arm base, latch slide, latch screw (specs, plans, checkable plans). Changed: pull stud
  dock variant (neck 60); dock plate (now a three-spoke plate, seats on a 300 mm circle); `stations.py`
  checks the arm half on the dock (seating gaps, latch shifts, overlaps with the lathe); `verify_plan.py`
  has a new `KEEP` command for sawn outlines.
- Finding and fix: the first dock plate left 52 mm of lever to the stud, needing 8 to 11 kN at the
  stud; the spider footprint has 150 mm all round and needs 3.7 kN at most. See ARM.md section 7.

## Eighteenth step: arm turntable (for review)

- New parts: turn deck, turn ring, turn pin, turn table (specs, plans, checkable plans). Changed: arm base
  (six M12 holes), latch slide (17.8 block). The deck covers the slide pocket, which retains the slide.
- `stations.py` checks the turntable stack on the arm base and the dock. Rotation drive, angle sensing
  and slip rings are not designed; see ARM.md section 8.
- View the arm dock close up with `python view.py --dock` (or `--stations` for the whole cell).

## Nineteenth step: arm lift column (for review)

- New parts: column base, top plate, rod, bush, carriage, lift nut, lift screw (specs, plans, checkable
  plans). `arm.py` places and checks the column (overlaps at three lift heights, rod bending); `stations.py`
  now puts the whole arm stack on the dock. `python view.py --dock` shows it.
- Boom, wrist, drives, limit switches and slip rings are not designed. See ARM.md section 9.

20. Boom and wrist (ARM.md section 10): eight new part types (`boom_flange`, `boom_tube`, `ram_tube`, `ram_foot`,
    `ram_head`, `wrist_arm`, `wrist_pin`, `wrist_head`) plus variants of `col_bush` and `lift_screw`; `arm.py`
    places the boom and wrist and checks reach, overlaps and weight. Stations moved to x720, z+210 and z-990.
    The tool plate, drives and slip rings are not designed.

21. Cradle gripper (ARM.md section 11): `grip_body`, `grip_screw`, `grip_jaw` (variants bar and disc); `python
    gripper.py` checks it on both cradles. Tool changer, spreader beam, nut driver, key turner, rotation drives,
    slip rings, dock support frame and rail car are not designed yet.

22. Lift travel 500 and tool changer (ARM.md section 12): `cpl_hub`, `cpl_cover`; `grip_body` now carries the tool
    half; `python coupling.py` checks it; `arm.py` places the tool and checks it at several poses.

23. Electrical paths (ARM.md section 13): tool-coupling contacts drawn and checked (`ins_bush`, `cpl_pin`,
    `cpl_post`; `cpl_hub`, `cpl_cover`, `grip_body` changed). The other five joints (dock, turntable, column,
    boom, wrist) are architecture only. Axis module envelope added to the gripper.

24. Collector (ARM.md section 14): `col_sleeve`, `col_ring`, `col_spacer`, `brush_bar`, `col_drum` and the changed pins,
    wrist head and arm, cover and deck; `python collector.py` is the stack builder, placed by `arm.py` (wrist)
    and `stations.py` (turntable, drum raises the column 90 mm).

25. Dock contacts and column and boom conductors (ARM.md section 15): `cond_strip`, `cond_bar`, `cond_back`, `boom_back`,
    `cond_bracket`, with changes to `dock_plate`, `arm_base`, `turn_deck`, `col_base`, `col_top`, `col_carriage`, `boom_tube`,
    `ram_tube`, `ram_head`, `wrist_arm`, `brush_bar`, `cpl_post`, `ins_bush`; placed by `arm.py` and `stations.py`.

26. Spreader beam (ARM.md section 16): two new `grip_jaw` fork variants (`fork_steady`, `fork_tail`) on the gripper body and screw;
    `python spreader.py` places it on the tailstock and steady studs; `python swing.py` swings the arm to each job;
    `verify_plan.py` accepts `part:variant`; `arm.tool()` gained an `edge` argument.

27. Nut driver (ARM.md section 17): `drv_body`, `drv_spindle`, plus variants `gear_fixed` drv_wheel and drv_pinion and
    `col_bush` drive; `python driver.py` checks it, `python swing.py drivers` swings the arm to all four clamp bolts;
    `arm.tool()` takes variant "driver".

28. Chuck key turner (ARM.md section 18): `key_body`, `key_shaft` and variant `col_bush` key, with the existing `drive_key`;
    `python keyturn.py` checks it, `python swing.py keys` swings the arm to the chuck worm; `arm.tool()` takes variant "key".

29. Tool stands (ARM.md section 19): `stand_plate`, `stand_post`; the dock plate is raised onto the rail car (`stations.DOCKY`);
    `python stands.py` checks the six stands, `python swing.py pickups` swings the arm to each.

30. Turntable drive (ARM.md section 20): `tt_frame`, `tt_shaft`; the ring gear is cut on `turn_table`; variants tt_pinion, tt_low, tt_top;
    `python turndrive.py` checks it; `stations.arm_dock` places it.

31. Axis-drive mounts (ARM.md section 21): `idler_pin`, `mod_bracket`; variants bm20, bm30, roll_pinion, lift_mod, hub_mod; ring gear on `wrist_head`;
    `python modules.py` checks the mounts; `arm.py`, `coupling.py`, `stations.py` place them.

32. Rail car and track (ARM.md section 22): `car_beam`, `car_tie`, `car_post`, `car_axle`, `car_wheel`, `car_rail`, `park_hook`;
    `python car.py` checks it; `stations.items()` places it; the outer two tool stands moved out to radii 800 and 900.

33. Latch recheck at 5.3 kN stud tension (ARM.md section 23): hand calculation, no geometry change.

34. Axis module sized (ARM.md section 24, `MODULE.md`): motor, slip clutch, pulse ring and 216:1 planetary in a 125 x 80 x 80 case, fit and gear checks in `python cadquery/axis_module.py`;
    replaces the ratchet stepper (to confirm); every mount changes (the module is 25 mm longer, six shafts are in other places).

35. Shared DC motor sized (`MOTOR.md`, `python tools/motor_size.py`): 20 W at 24 V for the module and 750 W at 110 V for the main drive, one family of about 14 part types as variants;
    the field coil sets the frame size (d73 x 69 for the module motor); needle winder and lamination press are the machines it needs.

36. Refit to the real module (ARM.md section 25): `cadquery/modenv.py` defines the box; gripper, key turner, nut driver (wheel 54 / pinion 22), latches, lift, boom (35-tooth last gear),
    wrist roll (6 mm bracket flange) and rail car are fitted and checked; the turntable is a worm drive (Joshua's choice, 2026-12-11):
    `tt_worm`, `tt_block`, `tt_coupling`, new `tt_frame`; worm wheel not yet throated or helical (G25).

37. Turntable brake, helical wheel, hob and totals (ARM.md section 25): `turn_rim` (bronze, helical 18.4 degrees), `turn_table` now a disc, `tt_hob`, `tt_drum`,
    `tt_band`, `tt_bpost`; `python tools/totals.py` (from cadquery/) gives the arm and car masses, moments, stud tension and car stability with the real 3.0 kg module.

38. Car end stops and rail fishplate (`car_stop`, `car_fish`, ARM.md section 25); `INTERFACE.md`: what the controller must drive, sense and run for the arm, car and lathe;
    mounting rule of the module in `MODULE.md`.
39. Lathe audit and main motor mount (2026-12-12): assembly check (`lathe.py`) clean except the known preload nuts, worm teeth and the parting station at -158; every checkable plan re-verified and matching, except the lead screw and tail screw (full-thread check does not finish; they were checked shortened earlier) and `tt_band` (no checkable plan). Open items of the lathe re-read against steps 8 to 12: bearing blocks, way bar ends, chuck worm socket, spindle bore reach and the tool reaching the jaws were already fixed there. New: motor (envelope), V cradle, sled, clamp and tension posts (`mot_vee`, `mot_clamp`, `mot_sled`, `mot_post`; `plate_foot` variant "slot"), both belts tensioned by sliding (DRIVES.md); `LATHE_ELECTRICAL.md` (loads, sensors, interlocks, wiring counts, half-nut options).
40. Half-nut drive by a rod along the bed and carriage conductor bars (Joshua's choices, 2026-12-12): `halfnut.py` (`hn_rod`, `hn_pinion`, `hn_coupling`, `hn_carrier`; `half_nut_cam` now has 46 teeth; holes in `screw_bracket`, `bed_end_plate`, `apron`) and `carriage_power.py` (`cb_back`, `cb_hanger`, strips, 8 bars, 2 shoes; 2 tapped holes in `saddle`). No overlaps at the carriage limits and both cam states; plans for all changed and new parts match. Not designed: the carriage selector, turret drives, clutches.
41. Clutch sizing (`CLUTCH.md`, `tools/clutch_size.py`): the toothed clutches cannot be held on by a coil in the 60 x 20 envelope (40 W against 5 W); pulsed shift with a detent, shift at standstill. Not drawn.
42. Sliding-gear shifting replaces the seven clutches (Joshua's choice, 2026-12-12; `CLUTCH.md`): `cluster` a/b/s, `shift_fork`, `shift_screw`, `shift_rod`, `shift_bracket`, `shifters.py`; `gearbox.py` and `spindle_drive.py` draw the clusters (items(a, b), items(sel)); drivers re-pitched (A z 314/356/398, B z 430/458, spindle d24 at z 264); plates a and b widened to x -165, drive plates to x 180, jack posts to x 140, shafts re-keyed. No overlaps in the 6 thread states and both spindle states; plans match except the forks (none checkable).
43. Carriage selector (Joshua: ratchet stepping switch, no extra bars): `selector.py`, parts `sel_plate`, `sel_shaft`, `sel_wheel` (12 teeth), `sel_bank` (four levels), `sel_wiper`, `sel_sleeve`, `sel_post`; two M5 holes in `saddle` (z -10, 20 from the saddle centre, y -105 in its frame); the unit sits on the saddle's -x face within its length, in `carriage_power.moving()`. Overlap checks at nine carriage/cross positions, tailstock and `lathe.py` clean; plans for all seven parts and the saddle match. Not drawn: pawls, levers, magnets (envelopes), return spring, banks' wiring.
44. Carriage selector linkage (2026-12-13): `sel_magnet`, `sel_core`, `sel_lever`, `sel_pawl`, `sel_detent`, `sel_pivot` (post and rivet); wheel teeth mirrored, `sel_plate` holes changed; the switch steps on around to home (12-k pulses), so the release magnet and return spring are dropped (LATHE_ELECTRICAL.md 5a). Overlap checks of the local assembly at four states and `carriage_power.py` at nine positions clean except 3 to 4 mm3 tip contacts; plans for all changed and new parts match. Not drawn: springs, coil, return-stroke ramp ride.
45. Selector springs and return stroke (2026-12-13): three stock tension springs (`sel_spring`), anchor pins (`sel_pivot` pin, pinhi), holes in `sel_plate`, `sel_lever`, `sel_pawl`, `sel_detent`; pawl deflection on the return stroke at most 8 degrees; no overlaps in the local assembly at three states and none new in `carriage_power.py`; plans match.
46. Turret drives (2026-12-13; Joshua: finish the open items): the index pin, bushes, lever and solenoid are replaced by a lift-and-turn Vee coupling (four ridges under `turret_body`, four grooves in `turret_base`, four stock springs). New: `turret_gnut` (clamp nut with teeth, module 1.5, 26), `index_ring` (module 2, 34, on a tube), `turret_pinion` (clamp 16 and index 19 teeth), `turret_bridge`, `turret_dowel` (ring 10, bridge 6), `turret_spring`; changed: `turret_post` (to y 123, collar), `turret_body`, `turret_base`; `turret_nut` is now the bridge lock nut; removed `index_pin`, `pin_lever`, `pin_bush`. Two axis modules on the bridge drive the nut and the ring; the tower is turned 90 degrees (clamp toward -x). No overlaps clamped or lifted at four stations, mid-index and at the nine carriage positions; plans for the new and changed parts match. Body now seats 0.1 mm higher on the flanks.
47. Lead screw drive selection (2026-12-13): the lead screw is driven through a sliding dog collar K on an output shaft O, from either the drive sleeve S (the carriage axis module through a 3 start worm and a 22 tooth worm wheel, 0.00042 mm per pulse) or the dog hub on the thread train shaft T, or from neither; rapid is the thread train (no third drive). New: `out_shaft`, `dog_collar`, `drive_sleeve`, `dog_hub`, `stp_worm`, `crank_shaft`, `crank`, `crank_pin`, `crank_fork`; changed: `drive_shaft` (variants full, t), `way_bar` (variants front, rear: pedestal and shaft holes), `screw_bracket` (variant ped); `lathe.lead_drive(sel)` places them (`lathe.items(..., drive="S"/"N"/"T")`) and `gearbox.py` draws the train shaft from z 120. No overlaps in the three states, with the gearbox, spindle drive and the carriage; plans match except the fork (no checkable plan). Not drawn: contacts, wiring, worm thread, keys and set screws, the pickup module's mount.
48. Shifter home contacts (2026-12-13; Joshua: shifter contacts and wiring): one home contact per shifter and for the lead screw selector crank instead of two end contacts (far end by count, protected by the slip clutch). New: `limit_collar` (fibre, on the guide rod), `limit_leaf` (spring bronze), `limit_bracket` (crank); `shifters.py` draws them, `lathe.lead_drive` draws the crank's; `way_bar` rear has two M4 holes. Wiring counts and positions in pulses: LATHE_ELECTRICAL.md 5c. No overlaps in all gearbox and spindle-drive states, the three selector states or the carriage positions checked; plans match except the leaf (hand bent). Not drawn: terminal strips, wire routes, the crank leaf's insulating washer.
49. Tooth-end chamfers and gear_free clean-up (2026-12-13): every tooth end of `gear_fixed`, `cluster` and the idler is chamfered 45 degrees by one module (`spur(..., ch=m)`), so a sliding gear can ride into mesh; the lathe plans carry the CHAM operations. `gear_free` is only the idler now (the three pin holes and the unused variants are gone; `TEETH` keeps the tooth counts that `gearbox.py` and `spindle_drive.py` read). Plans of all gear_fixed variants with plans, the three clusters and the idler match; no overlaps in the gearbox (two states) and spindle drive. Not checked: tooth contact under load with the chamfer (hand: with the chamfer equal to the module it reaches the pitch circle exactly, so the full 12 mm face width carries load at the pitch circle and only the tips are shortened).
50. Cross-slide conductors (2026-12-13): the turret modules ride on the cross slide, which moves against the saddle, and nothing carried their wires across (no flexing cables). Two strips on the cross slide's +z and -z faces (three bars each; redesigned in step 52, the first four bar version hit a d95 blank) with a brush shoe each on a hanger (`cs_hanger`) on the saddle's end faces; new variants `cond_strip` cross, cross4, `cond_bar` cross, `brush_bar` shoe_cross, shoe_cross4; the saddle gets four M5 holes; `lathe.cross_conductors` (part of `items`). `cb_back` 758 long. No overlaps at carriage, cross and station positions. Turret limit contacts: none drawn (clamp by stall, index by count). The hangers stick out 11 mm beyond the saddle ends, and the -z one hits the tailstock barrel unless its upright stops at y -42, so the saddle stops 6 mm farther from the tailstock base (tests at zc -563) and 11 mm farther from the steady rest (zc <= steady z - 141; was 130). Details: LATHE_ELECTRICAL.md 5d.
51. Chuck detent coil (2026-12-14; Joshua: continue until a question): the solenoid is drawn outboard of the chuck (chuck radius 80, the gap behind the back plate is only 21 mm, so a coil around the plunger there is impossible). `detent_bracket` variant wide (92 x 37 x 20.5, plunger bore carried out to x 86, two M5 taps y +-38) carries `detent_cup` (soft iron, flange d92, tube d82/d71, bolted on the end face), `detent_coil` (d70/d40 x 30, 960 turns d0.73, envelope), `detent_disc` (armature d40 x 8, on the plunger by a d4 cross pin), `detent_spring` (stock compression spring, envelope); `detent_plunger` variant long (79 long, pin hole at x 59.8). The coil pulls the disc against the pole face: plunger in the notch (x 41.2); spring retracts it 8 mm. No overlaps in `assembly.py` at three jaw radii. Plans: detent_bracket:wide, detent_plunger:long, detent_cup, detent_disc verified. Not done: the coil winding sheet, a lead-in chamfer on the tip.
52. Thread pickup drive (2026-12-14; Joshua chose the slow worm): the 36 tooth pinion on the sleeve wheel is replaced by a single start worm (`pk_worm`, pitch d54, 28:1) on a shaft along x under the way bars (0.5 mm clear), two bearing blocks (`pk_block`, M6 into new tapped holes in both `way_bar`, z 685 and 701), two collars, a 16/32 tooth gear pair (`gear_fixed` pk_small, pk_big, new variants; `sleeve_pinion` removed) and an axis module on the +x side (face x 124, y -172, z -77). 33.6 s per mm of shift (67 s for 2 mm), 0.000055 mm per pulse, self-locking. The saddle keepers are trimmed at the front end (z +62 instead of +90, two bolts instead of three) so the shaft clears them at the head limit; the saddle's third keeper hole is unused. `lathe.pickup_drive` draws it. No overlaps at shifts -2, 0 and 2; plans verified for `pk_worm`, `pk_block`, both gears, `keeper`, `way_bar` (both).
   Step 50 corrected in step 52: both conductor stacks are three bars (modules share the armature pair, the clutch feed chooses), shoes and hangers stay below y -48, the shoe/hanger bolt holes now line up (they did not), the hanger shelf is level with the saddle top; variants `cond_strip` cross4 and `brush_bar` shoe_cross4 are gone.
53. Cradle seated contacts (2026-12-14): each station cone sits in a fibre sleeve (`st_sleeve`, tube d16, flange d22 x 2 flush with the plate face, so the seating height is unchanged); the cone spigot gets an M4 tap (`seat_cone` tap, station variant only) for the wire lug; `station_plate` holes are d16 with a d22 x 2 counterbore at both cones (the pad stays pressed into the plate, grounded). A cradle that touches both cones and the pad closes two circuits (cone to pad), one per cone: four sense inputs for the two stations. No overlaps, gaps 0 (touching) for both sizes. Not done: wires, the dock cradle, chips lodged on the seats.
54. Half-nut key flat (2026-12-14): `hn_rod` has its 7.2 across flat along the whole length (milled on the horizontal mill, plan added); `hn_pinion` has the matching D bore (plan: a polygon cut, 120 sides). The flat only removes material, so the earlier overlap checks stand.
55. Fork plans and half-nut rod phase (2026-12-14): checkable plans for `shift_fork` a and b (outline by KEEP with a 360-sided polygon of equal area, then the groove, slot and two bores; verified). `shift_fork` s and `crank_fork` have only the human plans: the same style of plan builds the right solid, but the checker's boolean returns an empty intersection for them (found by comparing volumes: they agree to 0.01 percent). `halfnut.py` now turns the rod with the pinion (the key flat of step 54 would otherwise clash with the D bore at 17.9 mm3); the controller must turn the rod to the mesh phase, which it does anyway. Half-nut checks clean.
56. Swarf, option 1 passive (2026-12-14; Joshua: option 2 but start with 1): (a) way wipers: a felt pad (`wiper_felt`, 30 x 6 x 6.4) glued to a steel plate (`wiper_plate`, 30 x 3 x 6.8, two M4 taps) in a pocket 30 x 9 x 7 in the saddle underside above each bar at each saddle end, held by two M4 screws from the top (four pockets, eight clearance holes in `saddle`); nothing sticks out, so no travel is lost. (b) cross slide wipers: steel plate `xw_plate` (3 mm, two M5 into the end face holes already in `cross_slide`) and `xw_felt` (14 high, on both flanks of the saddle rail) at each end of the slide; the plate clears the cross screw bracket with a bridge over it, so the channel around the cross screw is not sealed. (c) lead screw wipers: `ls_bracket` (L bracket under the saddle, two M5 into new tapped holes in the saddle underside) and `ls_felt` (split felt ring od 26, bore 20) on each side of the apron; the saddle's head limit is zc <= -141.5 (was -138) and the tail limit moves 3.5 mm. (d) chip pan: `chip_pan`, 2 mm sheet sloping 8 mm across 190, low edge at x -95, lips on the high side and the ends, in two sections (front z -768..-106, rear z -48..268) either side of the pickup worm; chips are meant to leave the bed sideways onto the bench for the brush tool of option 2. No overlaps at three saddle positions and at cross positions -70..70; plans verified for `wiper_felt`, `wiper_plate`, `saddle`, `xw_plate`, `xw_felt`, `ls_bracket`, `ls_felt`; `chip_pan` has only the human plan. Not covered: the lead screw between the two wipers is open to falling chips, the turret Vee coupling, the chuck and the cradle seats (option 2 brush, next); the pan's supports and the chip bin on the bench are not drawn.
57. Swarf, option 2 chip brush tool (2026-12-14): new tool `brush_tool.py` (`brush_body`, 100 deep lower block on the key body layout, and `brush_head`, 90 x 70 bristles 156 below the seat plane, 16.8 kg); stand `brush` in `stands.py` (arc 70 degrees, radius 900, `stand_post` variant brush 140), `arm.tool(variant="brush")`, `swing.py pickups only brush` (pick-up in range, lift 74, no overlaps) and `swing.py brush` (sweep poses). Findings: the bar tops and the bench at the pan's low edge are reachable and clean along z -400 with the saddle parked at the head end; the cross slide and bench near the saddle, the turret top, the bench by the pickup worm and the near-dock bench are not reachable (details: ARM.md, Chip brush tool). The brush has no moving parts. Plans verified for `brush_body`, `brush_head`. Open: a chip bin and where the brush pushes chips, brushing the Vee coupling, the cradle seats and cones (the station benches at x 350 lie inside the 610 reach; they need the car moved), the M10 screws of the head.
58. Chip bin and tower clearance (2026-12-13; Joshua: design a chip bin, then carry on): `chip_bin` (2 mm sheet tray, outer 100 x 70 x 70 at x -200..-100, z -745..-675, bench y -240, the +z wall cut to the floor so the brush sweeps chips in over a 2 mm sill); in `lathe.items` as a bench item. The brush (head centre x -149, tips at y -238) enters the bin at z -690 and -705 with no overlaps (reach ext 295 to 300 of 320), the steady rest parked at z -420 and the tailstock at tip -250; the steady rest left at -700 hits the arm there, and a tailstock parked at -250 clashes with the arm over the strip at z -560, so both must be parked at the head end before the strip is swept. The strip x -194..-104 can be swept from z about -730 to -49 from the dock position (reach 930); further needs the car. Emptying the bin is not designed (by hand, or a handle for the gripper). Tower clearance to the arm (open item): gripper (bar and disc) swung to the chuck with the saddle at zc -158 and the turret at stations 0 to 2 (3 not finished): no overlap of the arm with the tower. The same poses show the gripper jaw `jaw_n` overlapping the new chuck detent coil (`detent_cup`, `detent_coil`) at x 86 on the +x side of the chuck by about 9000 to 14000 mm3; the pose (body along -x, roll -26.6, `swing.py`-style estimate) is not a defined chuck loading approach, so this is a finding, not a verdict: the loading approach and its side are open.
59. Chuck loading approach (2026-12-14), `cadquery/chuck_load.py`: the gripper with the long cradle (bar d95 x 370, work axis along the lathe z) swung to the chuck from the +x side. The detent coil clash of step 58 came from centring the cradle on the chuck (z -30); the cradle must stand beside the chuck, with only the work end in the jaws. Rule: the work end goes to the chuck body face (z -42), so the work centre is z = -42 - length/2 (for the 370 bar: z -228); the gripper jaw lips (56 wide) then sit at z -256..-200, 170 mm from the coil (z >= -30). Result at work centre z -228 (saddle parked at zc -480, cross slide retracted c = 60, turret station 0): turntable -166.9 degrees, ext 129, roll -13.1, lift 196 of 500; no overlap of the arm, cradle or vees with the lathe, tower or detent coil; the work only touches the chuck body face (the jaws grip from z -68 to -42, 26 mm). With the cross slide at c = 0 the tools (`bit`, `probe_holder`) overlap the work, so retract it; with the saddle at zc -158 the wrist hits the turret modules (`t_cpinion_module`, `t_ipinion_module`) and the work meets the tower, so park the saddle at or below about zc -480 for loading (a 370 bar spans z -413..-43). Not done: the short cradle (discs, d230) approach, the tailstock and steady rest parked positions with the arm there, and the unloading approach (the same in reverse).
60. Detent coil winding, plunger chamfer, station recovery, disc loading (2026-12-14): (a) CORRECTION to step 51: 960 turns of d0.73 (402 mm2 of copper) cannot be wound in the 450 mm2 coil section; the winding sheet in CLUTCH.md now gives 448 turns of d0.8 in 14 layers of 32 (fill 0.6), 9.3 A and 4170 ampere-turns for pull-in, and a series-resistor economiser (about 17 ohm, opened by a contact when the plunger is home) for holding at 1.2 A; the envelope `detent_coil` stays d70/d40 x 30. (b) `detent_plunger` tip gets a 0.8 x 45 degree lead-in on both long edges; plans `detent_plunger` and `:long` verified. (c) Station recovery after a power loss: touch procedure written in LATHE_ELECTRICAL.md (untested). (d) The thread-trim slide is removed from the open list (replaced by step 52). (e) FINDING, disc loading: a d230 disc in the short cradle puts the work axis 177.6 above the cradle top (15 + 115 x 1.414), so the cradle underside is 189.6 below the chuck axis, 70 mm below the top of the bed bars (y -120, x 40..70), and the 200 wide cradle plate cannot be brought to the chuck. A d95 bar sits 82 above the cradle top and just clears the bars (step 59). Options for Joshua: a narrower cradle plate (the seats at x +-60 force 200 wide); a gripper that holds discs by the rim without a cradle; or chucking discs from the tail end through a longer bed.

61. Disc loading, rim gripper (2026-12-14; Joshua chose option 2, "a pipe grip, not the tips of pliers"): `parts/grip_jaw.py` `make_rim()` (jaw leg 40 thick, pad 140 high with a 120 degree V notch on the disc's horizontal diameter, apex 21.8 behind the leg face, contact lines 30 degrees above and below the diameter; legs 56 long). `gripper.gripper(..., "rim")` and `gripper.check_rim()`: the d230 x 60 disc in the short station's vees, jaws closed at s = 10 touch it with a 0.01 gap and stay 8 mm from the vee blocks; open (s = 20, 33) no overlaps. The 90 degree V first proposed would have touched the rim exactly where the vee blocks do (45 degrees below the diameter); 120 degrees was chosen. The cradle and vees stay on the station cones, so the station does not change. `cadquery/chuck_load_rim.py` (`CC=60 python chuck_load_rim.py -72`): the arm with the rim gripper and the disc at the chuck (disc back face at the chuck body face z -42): turntable -156.2, ext 177.1, roll -23.8, lift 268.5, in range, no arm overlaps with the lathe (saddle -480, cross slide c 60). The disc overlaps the three chuck jaws (21564 mm3 each): see OPEN_ITEMS. Disc thickness 60 is the `work()` stand-in, not a spec value. No checkable plan yet for `make_rim`.
62. Disc spigot (2026-12-15; Joshua: "a spigot sounds fine"): new part `disc_blank` (d230 x 60 disc with a chucking spigot d80 x 26.5 on the back face; human plan only in `plans/`, no `spec/` or checkable plan yet). The chuck jaws (grip height 26, bars to d95) hold the spigot at z -68..-42, so the disc stands at z -128..-68, clear of the chuck body (r80) and the detent coil. `chuck_load_rim.py -98` with the saddle at -480 and c 60: turntable -157.9, ext 167.0, roll -22.1, lift 268.5, in range; no overlaps of the arm or the disc with the lathe (jaws excluded). The spigot overlaps the three jaws by 1089 mm3 each: the jaws sit at their displayed (closed) radius, below the spigot's r40, so this is a jaw-position setting and not a clash. The disc is chucked by the spigot for facing.
63. Disc unload path (2026-12-15), `chuck_load_rim.py -130 -170 -230` (saddle -480, c 60, tailstock and steady at their default parked positions): the gripper pulls the disc out along -z with the spigot clear of the jaw tips from centre -130 (z -100..-74 against jaw tips at -68). Poses: centre -130 turntable -160.1, ext 155.5, roll -19.9; -170 turntable -163.0, ext 142.9; -230 turntable -167.5, ext 127.6; lift 268.5 throughout, all in range, no overlaps of arm or disc with the lathe. The load and unload paths therefore share one corridor; the tailstock and steady need no special parking for the disc (the long-cradle bar case of step 59 still wants the tailstock at the head end).
64. Detent economiser contact and resistor (2026-12-15): the hold circuit of step 60 is now drawn. A carbon brush on the bracket's +y side shorts the 17 ohm hold resistor through the steel plunger (chassis return) until the plunger is home, where a d9 x 7.2 relief on the plunger (`detent_plunger`, `TURN 25.2 32.4 9` in both plans) lifts it clear. New parts `det_sleeve`, `det_brush`, `det_bspring`, `det_bcap`, `det_resistor` (envelope, unplaced); `detent_bracket` wide variant gets a d8 radial bore (y 4..46 at x 70, z 16) and two M4 taps at x 62 and 78 (plan lines added). Checks: detent_plunger, detent_plunger:long and detent_bracket:wide plans verify; the new brush parts do not overlap anything in the head assembly (clearance brush to relief wall 0.6, brush tip to relief floor 1.3); the brush tip sits 0.2 inside the plunger surface when retracted (spring preload). The first attempt put the wiper under the bracket, which hits the chuck back plate (top z 8, only 0.5 under the bracket), and a flat strip is thin in the wrong direction, so it was replaced by the brush. `plans_x/detent_bracket.txt` (the default 30 wide variant, unused) was already stale (it describes a 12 long stock); nothing in the assembly uses it.
65. Hold resistor placed (2026-12-15): `det_resistor` is in `lathe.items` as a bench item (final frame, x -150, y -222, z 300..430, behind the head end plate; no overlaps, 68 mm to the end plate); the wiring is in LATHE_ELECTRICAL.md 5e. MEASUREMENTS.md regenerated.
66. Tower terminal strips (2026-12-15): `tw_strip` (variants p and n, fibre 120 x 12 x 6, six M4 stud holes at pitch 15) on both end faces of the tower bridge; `turret_bridge` gets four M5 taps at native z -60 and 10 on both end faces (plan lines added and verified); items `t_strip_p`, `t_strip_n` in `lathe.turret`. No overlaps at five carriage, cross and station poses. The terminal assignment and the wire list with lengths are in LATHE_ELECTRICAL.md 5f; the wires and studs are not drawn, and the module terminals are assumed. MEASUREMENTS.md regenerated.
67. Selector step magnet winding (2026-12-15): CORRECTION to step 44 and LATHE_ELECTRICAL 5a ("about 1 A at 24 V" would need 2000 turns that do not fit the coil window, the same error as step 51). Winding sheet in 5g: 500 turns of d0.36 in 10 layers of 54, 3.4 ohm, 7 A, about 3500 ampere-turns for a 20 ms pulse; bar 5 carries 7 A pulses; stepping heat checked by hand. The coil envelope (`sel_coil`, od 20, bore 8, 22 long) is unchanged, comment updated in `selector.py`.
68. Checkable plans for `shift_fork` s and `crank_fork` (2026-12-15): `plans_x/shift_fork_s.txt` and `plans_x/crank_fork.txt` (outline KEEP with a 720-segment arc, the C of the ring, then planing of the ring faces, the groove bore and the crank slot). Both verify. The step 55 failure was in the checker's exact boolean (OpenCascade returned a negative common volume for shift_fork s, tangent arcs and coincident faces; the crank_fork plan passes the exact boolean when written correctly); `tools/verify_plan.py` now retries a failed comparison once with a fuzzy tolerance of 0.01 mm and prints "(fuzzy boolean 0.01)" in the line when it needs that (only shift_fork s did). A 120-segment arc was too coarse (4.6 mm3 of chord deficit); 720 segments leave under 0.2.
69. Gearbox plate b plan (2026-12-15): `plans_x/gearbox_plate_b.txt` (outer plate: planed to 10, three shaft bores d22.02, two d16 screw bores and the d10.2 blind guide holes, post and tie holes, two d8.5 holes at x -36); verified, as is the existing plan for variant a. `parts/gearbox_plate.py` variants are now tuples (`{"a": (True,), "b": (False,)}`) so that `verify_plan.py` can build them; `gearbox.py` still calls `make(True)` and `make(False)` directly and is unaffected.
70. Half-nut pinion neck and cam tooth roots (2026-12-15): hand check, no geometry change. The pinion neck (wall 2.9 mm) sees under 1 MPa torsion and the 16-tooth Lewis bending is about 30 MPa; the cam's 1.25 mm web by the slot ends sees about 50 MPa locally with the guessed 1 N.m turning torque, and the cam teeth 22 MPa; both are safe by a factor of 4. The 1.25 mm web is a milling risk (finish the slot ends before cutting the teeth), recorded in LATHE_ELECTRICAL.md 5h.
71. Worm threads, tooth phase, keys and set screws (2026-12-15), hand check recorded in DRIVES.md. Findings: no tooth phase issue (axial alignment right); the stepper worm's centre distance is 0.175 mm short of the pitch circles (27.2 against 27.375): the thread is specified shallower (od 24.4); the wheels are drawn spur and must be cut helical (11.7 degrees stepper, 1.6 pickup); the module's 5.4 N.m rating would put about 400 MPa on the 22 tooth wheel, so the stepper module's clutch must be limited to 1.3 N.m while the dog collar is at S; the 3 start worm is not self-locking (the pickup worm is); the short keys check out. No geometry changed.
72. INTERFACE.md (2026-12-15): a section "Lathe additions the controller must honour" collects what the controller design inherits from steps 60 to 71: the stepper module's 1.3 N.m clutch limit while at S, the selector's 7 A 20 ms pulses on bar 5, the detent's automatic hold through the brush shunt, the turret's power-up recovery and the new wiring. No geometry changed.
73. Tower springs, pinion keys and module bolts (2026-12-15): hand check in LATHE_ELECTRICAL.md 5i. ERROR FOUND in step 46: the four turret lift springs (5 N each, free length 16.2) cannot hold the 4 kg turret at the lifted position; the stock spring is now specified with a free length of 20.2 and a rate of 3.8 N/mm (15 N each lifted, 31 N clamped, wire d1), with no change to the drawn envelope lengths (16.2 lifted, 12 clamped). The pinion keys (16 and 33 MPa) and the module bolts (27 N per bolt) are fine.
74. Turntable brake (2026-12-15), hand design, nothing drawn: the band torque is re-derived as two capstan halves, 6.07 N.m against 3.93 needed (margin 1.55); the release wedge opens the ears by only 0.63 mm, 10 degree flanks, 86 N push, not self-locking, return spring over 23 N; the detent magnet family with the economiser does it at 28 W hold, fail safe. Placement (plunger on y at x 127.5, z 107, cup out at y -105 or further) and the wedge and bracket parts remain to draw. ARM.md "Turntable brake: band re-derived and release designed by hand".
75. Turntable brake release drawn (2026-12-15): `parts/brk_plunger.py` (the detent plunger with a wedge end: tip 4.8 tapering at 10 degrees a flank over 3.4 mm to 6.0, 11.2 tall with a 6 wide fork slot over the ears' spring bolt, flat stem 4.6 thick, d12 body 71 long, relief for the economiser brush), `parts/brk_stand.py` (steel block x 90..165, y -117..-80, z 40..94 on the frame plate, two M8 bolts, two M5 taps for the bracket) and `cadquery/brake_release.py` (the detent bracket (wide), cup, coil, disc, spring, brush parts and plunger moved to the turndrive frame: axis along y at x 127.5, z 108, wedge end at y -47 released, 8 mm out braked). Checks, released and braked: no overlap with the band, post, frame, table, deck, base or drum (first attempt had the plunger overlapping the band by 303 mm3 and the stand cutting the table and deck by 130 and 259 mm3: the wedge was 12 tall against 13.2 ears with the spring bolt in the way, now forked, and the stand was 22 mm too wide; the axis went from z 107 to 108 to centre on the ears at 102..114). Clearances: bracket to table rim 3.5 mm, cup to rim 28.9, stand to post 8.0, stand to rim 5.4; stand, bracket and plunger 1.6 kg. The wedge touches the band ears (gap 0.0) when released, as intended. Not checked: the wedge and ears at the clamped gap in the exact release state (hand figures in ARM.md), and a full lathe.py run (unaffected). The stand and bracket are not placed in `lathe.py` (arm part, run by `brake_release.py`). `view.py --brake` shows it (`--brake-on` for the applied state); the view uses the turndrive frame, where z is up, so the display axes are rotated against the lathe views.
76. Disc blank spec and plan (2026-12-15): `spec/disc_blank.txt` and `plans_x/disc_blank.txt` (stock d232 x 88 bar, face both ends, turn the d80 spigot over 0..26, turn the d230 disc over 26..86) added; the plan verifies. Mass 20.6 kg (the earlier 60 thick disc, d80 spigot). Grip, hand check with an ASSUMED 1 kN radial force per jaw (the chuck's real clamp force is not in the record): friction torque on the d80 spigot 3 x 1000 x 0.15 x 0.04 = 18 N.m against about 1 N.m of turning torque (a guess), and the 20.6 kg disc's weight (202 N, centre of mass about 43 mm beyond the grip centre) tips it with 8.7 N.m, which the 26 mm jaw length carries as a 335 N couple: both fine. Bearing pressure of the jaws on the spigot is a few MPa. The jaw display radius for the spigot and the axial stop face are still open.
77. Hold resistor cradle and plans (2026-12-15): `det_rblock` (stoneware, 44 x 28 x 17 with a d31 groove, plan verifies) x2 under the hold resistor, which rises 8.5 mm (tube axis y -213.5, wire envelope on the groove, no overlaps with the chip bin or anything else in `lathe.items`, targeted check at saddle -330). New checkable plans, all verify: `detent_bracket` (the stale default; now x 49..86 with the long guide), `det_sleeve`, `det_brush`, `det_bspring`, `det_bcap`, `grip_jaw:rim` (the rim jaw is now a `grip_jaw` variant, `make(rim=True)`), `brk_stand`, `det_rblock`. Not planned: `brk_plunger` (a flat wedge on a round stem sticks out of the d12 stock envelope at the corners; the plan system needs a stock that is not round there). The hold wire, brush and thermal checks are in LATHE_ELECTRICAL.md 5j: no new error (a 60 s hold heats the tube only about 8 K); the 60 s timeout is a design condition for the resistor.
78. Chip pan supports (2026-12-15): `pan_shim` (variants low h 11.2, high h 17.9, 20 x 30 mild steel blocks; plans verify): eight in `lathe.items` (two per side per pan section, at z0 + 40 and z1 - 70), x -90..-70 and 70..90 on the bench; the sheet touches each block along its low edge and is tacked to it. No overlaps at saddle -158, -330 and -620. The first heights (11.6, 17.8) overlapped the sheet by 54 mm3 each (the sheet underside is lower at the block's low edge than at its centre).
79. Selector, bed module and detent wiring, jaw grips (2026-12-15), hand design (LATHE_ELECTRICAL.md 5j, `CHUCK.md`, INTERFACE.md 6 and 7). The selector gets 14 conductors (about 3.8 m) and a terminal strip, positions 4 and 5 stay spare; the bed has seven modules and four home contacts to a head-end junction strip (about 37 m of d1.0 in all); the detent wiring gauges are d2.0, d1.5 and d1.0, with a controller watchdog on the coil current. CHUCK.md: bar stock is held on the flat jaw faces (line contact, about 170 MPa Hertz peak at the assumed 1 kN), the d80 disc spigot on faces bored in place to d80.04 (procedure with a setting ring and a pulse count; 1.4 MPa on the seat). Findings: the chip bin holds only about 50 to 90 cm3 of removed metal (100 x 70 x 70 mm interior about 430 cm3 of loose swarf at 10 to 20 percent fill), roughly one roughing cut on a disc, so it cannot serve an unattended run: a decision is needed (see OPEN_ITEMS). Not drawn: the selector terminal strip, the junction strip, the bar feeds, the wires.
80. Chip bin enlarged, hand maintenance decided (2026-12-15; Joshua: bin option a, brush-unreachable surfaces option a): `chip_bin` is now 150 wide x 120 high x 160 long (outer x -250..-100, z -835..-675; the +z wall is still cut to the floor and the +x wall stays at -100, so the brush strip x -194..-104 and the sweep are unchanged): about 2.7 litres inside against 0.43, which holds the swarf of about 270 to 540 cm3 of removed metal (loose swarf at 10 to 20 percent fill), 6 to 12 times the old bin (one 1 mm facing cut on a d230 disc removes 41 cm3). It is emptied by hand at power lockout (two bent d10 rod handles, stock hardware, not drawn; 3 kg full). No overlaps in `lathe.items` at saddle -158, -330, -620. `swing.py brush`: the bin pose had tips at y -240, 2 mm into the bin floor; corrected to -238 (the floor top) and the brush head now clears the bin (the remaining overlaps in that pose are the steady rest left at its default z -700, as already noted in step 58: park it at -420). The Vee coupling, chuck seats, cradle seats and cones, the lead screw between the wipers and the turret top are cleaned by hand at lockout (no mechanism). The list of what must be done by hand at lockout is in OPEN_ITEMS.md. Sources: LATHE_PILOT_SPEC.md unchanged.
81. Full assembly run and the last lathe notes (2026-12-15): `python lathe.py` (all 18 carriage and cross poses, the four stations, the new pan shims, resistor blocks and the enlarged chip bin included) runs clean: no invalid or multi-solid parts, 52 screw holes checked and none blocked, and the only overlaps are the known ones (spindle preload nuts 757 mm3 each and the chuck worm teeth 136.9 mm3, both on unmodelled threads; the parting station at saddle -158: `jaw1` with `boring_holder`, 281 mm3, the known limit of -159). The selector gets no terminal strip (the contact screws are the terminals; LATHE_ELECTRICAL.md 5j addendum). New finding in that addendum: the detent brush's break of 9.3 A into the 17 ohm resistor is an arc of roughly 5 to 30 J per grip (hand estimate), so the brush erodes; options listed there, nothing changed.
82. Cross slide axis module placed (2026-12-15): the module (`x_module`, 125 x 80 x 80, shaft along +x) sits beyond the saddle's -x end, face at x -214, y -123..-43 (final frame), z zc +-40, and drives the cross screw through a new coupling sleeve `cross_cpl` (od 24 x 40, x -214..-174, d15 bore on the module shaft, d8 bore on the screw shank; key and taper pin standard hardware, not drawn). The screw's -x stub is now a d8 shank from x -194 to -99.9 (was -112..-99.9); `cross_screw` plan updated and verifies, `cross_cpl` plan verifies. The module is in `lathe.items`; no overlaps with any lathe part at saddle zc -141.5, -158, -330, -563, -620 (head limit to tail), cross slide -60, 0, 70, and stations 0 and 2 (3 and 1 only at -330/-158). Why this end: the +x end also clears everything, but the pickup module (x 124..249, y -212..-132, z -117..-37) would meet a module at its face x 214 at saddle positions above zc -157 (head limit -141.5), and a face at x 250 needs a 119 mm unsupported shank; the -x end has neither problem. Numbers (hand): 0.0023 mm of screw travel per pulse (3 mm lead, 1296 pulses per turn), against the 0.005 mm asked for in DRIVES.md; torque at 500 N of cutting force about 0.8 N.m at the screw (efficiency 0.3), 15 percent of the module's rated 5.4 N.m. A test of the first placement used y -63 (the screw's pre-shift height) instead of -83 and found phantom clashes with the slide; the corrected test is clean. NOT DONE: the module's support. 3 kg hangs 114 to 239 mm from the saddle's -x end face (bending about 7 N.m on a bracket), and that face is crowded (xbr_n, cb_hanger, selector plate and their M5 taps), so the bracket is open.
83. Detent economiser contact with magnetic blow-out (2026-12-15; Joshua: magnetic blow-out coil): a blow-out field cannot work at the brush as drawn, because that arc forms inside the d13 bore of the steel bracket, which shunts the field. The break therefore moves to a separate contactor above the cap. `det_brush` is now a trip pin that carries no current (no pigtail); a fibre rod `ec_rod` (d3, x 70, z 16, y 17.8..62) stands on its collar through the spring and `det_bcap` (hole enlarged d1.6 -> d3.2; plan updated and verifies) and lifts a 0.25 mm bronze leaf `ec_leaf` (with a d5 carbon button) while the pin rides the plunger body, closing it onto the fixed carbon of `ec_post` (strap on the `ec_base` column, 2.0 mm gap when open). When the relief arrives the brush spring (about 4 N) drops the pin 1.5 mm and the leaf springs open. The blow-out: soft-iron U yoke `ec_yoke` (plain iron, pole faces 9 mm apart either side of the contacts), series coil `ec_coil` (about 30 turns of d1.2 insulated, 9.3 A x 30 = 280 ampere-turns, roughly 40 mT in the gap; hand estimate), and two fibre chute plates `ec_chute`. The coil carries current only while the contact is closed (pull-in), so a 1 s rating is enough. Circuit: N -> fixed contact -> moving contact -> blow-out coil -> chassis stud, in parallel with the 17 ohm hold resistor path (LATHE_ELECTRICAL.md 5e). Polarity must drive the arc toward -x (into the chute). Placed in `assembly.py` after `det_bcap` (head frame, beyond y 52); no overlaps at three carriage poses. Arc energy estimate falls from 5..30 J to about 1..3 J per grip (hand estimate, not tested). The 17 ohm resistor path and thermal check are unchanged.
84. INVALID (2026-12-16: the overlap check left out carriage_power and the selector; the parts clash and are no longer placed in `lathe.py`; see OPEN_ITEMS.md). Cross slide module support (2026-12-15; Joshua: option 2, option 3 as fallback): the module is carried by the -x screw bracket `xbr_n` rather than by a new bracket on the crowded saddle face. `xmod_leg` (steel plate x -122..-110, y -116..-76, z +-30) lies on the bracket's outer face and the bracket's two M5 saddle bolts (longer by 12 mm) pass through its counterbored holes and clamp both; `xmod_bar` (steel flat 208 x 8 x 80, x -330..-122, y -111..-103) is screwed to the leg's lower part (two M5 along x) and the module sits on it (four M5 up into its housing, taps in the housing not drawn). The leg stops at y -76 so it stays clear of the cross slide's travel. Hand check: 3 kg module plus about 1 kg bar, about 5.8 N.m about z; the leg's bottom edge bears on the bracket's bottom edge (y -96) and the two bolts, 8 mm above it, carry about 725 N tension in total, which is small for M5; the bar deflects under 0.1 mm. Both parts have verified plans; no overlaps at six carriage and cross poses (zc -141.5 to -620, c -60 to 70). Fallback (option 3): an arm over the saddle top, not needed unless the bolts or the `xbr_n` bearing fail the real check.
85. Plan for `brk_plunger` and a full run (2026-12-16): `brk_plunger` has a checkable plan (`plans_x/brk_plunger.txt`: d13 stock, turned d12 body, d10 stem, d9 relief, tail tap, then milled flats, wedge taper, fork slot and cross hole; verifies) after removing a 0.5 mm overlap of the stem cylinder with the flat in the part itself (the brake release is still clean). The full `lathe.py` run after steps 83 and 84 found one new overlap: the steady rest clamp (`sr_clamp_f`) touched the chip pan's high lip (`pan_front`, 240 mm3 over 2 x 3 x 40, in every steady-rest pose). The high lip is now 9 mm instead of 12 (`chip_pan.py`; the end lips stay 12); rechecked clean at two steady positions. The other overlaps are the known ones.
86. Wire schedule and a routed sample (2026-12-16; Joshua: schedule for everything, plus a random sample as routed 3D tubes to get an information multiplier): `wires.txt` (83 wires, 43.6 m, `tools/make_wires.py`), head-end junction rails `jn_rail` (new, in `lathe.items`, no overlaps), and 8 seeded random wires routed by A* through the whole assembly (`cadquery/wire_route.py`, `wire_astar.py`, `wire_report.py`; `wire_routes.txt`; clash-free in OpenCascade). Result in `WIRES.md`: a routed wire needs about 4x the information of a schedule row (1.6x to 9x by method), the schedule's lengths were 42 percent too long on the sample, and the routes are clash-free but unsupported (loom clips and trays are not counted). Along the way I found that the step 84 support was invalid (README step 84, OPEN_ITEMS.md). Not a mistake of this step: the first junction rail position hit gearbox plate_a and was moved before any result.
87. Cross slide module support, outrigger (2026-12-16; Joshua: try one, then the next): attempt 1, an outrigger arm outside the slide's z extent, works, so the other options were not needed. `xmod_arm` (steel, milled from 239 x 56 x 10 bar; flange x -108..-100 on the saddle's -x end face between the selector plate edge and the conductor hanger, arm x -339..-108 at final y -96..-60, z -89.5..-79.5: over the conductor backplate (top -96), outside the cross slide's z +-70 and its -z conductor strip) carries `xmod_back` (steel plate x -347..-339 at the module's -x end face, z -89.5..48; two M5 into the module). Two M5 through the flange (final y -111, -101, heads below the arm) clamp it to the saddle (new taps). Hand check: about 9 N.m about z, bolt tension up to about 560 N, torsion 3.3 N.m about x, deflection under 0.2 mm. Verified plans for both; no overlaps against `lathe.items` plus the conductor system and selector (`carriage_power`) at seven carriage and cross poses (zc -141.5 to -620, c -60 to 70). A full `lathe.py` and `carriage_power.py` run follows. The step 84 parts `xmod_leg` and `xmod_bar` are deleted.
88. Chuck clamp force (2026-12-16): replaced the assumed 1 kN per jaw by a hand calculation from the key torque (CHUCK.md section 3): about 0.6 to 0.9 kN per jaw at large openings, up to 1.3 kN for small bar, grip torque on the d80 spigot about 12 N.m. The result limits disc work to light cuts; the key torque is still an assumption.
89. Full checks after steps 83 to 87 and a miss from step 80 (2026-12-16): the full `lathe.py` run is clean apart from the known overlaps (steady rest and chip pan are clean since the lip change of step 85); `carriage_power.py`, which my steps 80 and 81 did not run, showed the enlarged chip bin of step 80 overlapping the conductor backplate `cb_back` by 600 mm3 (its floor over z -705..-675). The bin is shortened to 129 (z -835..-706, about 2.2 litres; `chip_bin.py`). The arm's brush pose in the bin (swing.py `brushing`) shows no overlap with the bin, the backplate or the pan. The same pose, with or without the shorter bin, collides with the steady rest frame (`sr_frame` parked at z -700), and the brush poses at z -250 and -150 collide with the new cross module `x_module` (step 82; swing.py was not rerun then): both are open (OPEN_ITEMS.md). The two selector contacts at 3.7 mm3 (wheel against pawl and detent) are the accepted ones of step 67.
90. Tower spring and screw geometry (2026-12-16): `turret_spring` is now a true helical coil (wire d1, outer d8.6, one closed turn at each end and 6 active turns, pitch (l - 3) / 6: 2.87 free, 2.2 lifted, 1.5 clamped; volume 150 mm3, rate by the wire formula 3.75 N/mm, matching the 3.8 of step 73); it is three end-to-end sweeps kept as one compound (OCC fuses them wrongly). `turret_post` has real M16x2 threads (trapezoidal `trap_thread`, depth 1.1) on y 6..22, 64..103 and 110..123, all in one thread phase; its plan now uses THREADCUT and verifies (slow, about 4 minutes). The nuts and the base hole stay plain bores (d16, d14), so the post against base, clamp nut and lock nut is accepted in `lathe.threaded()` like the other threaded pairs; the springs and post are clean against the turret at clamped and lifted stations (station 0 checked).
91. Brush sweep parking (2026-12-16, Joshua: park the steady and tailstock elsewhere): `swing.py brushing` now tries a list of (steady z, tailstock tip) parkings for each pose and stops at the first clean one. Result: "brush into the chip bin z -715" is clean with the steady at z -450 and the tailstock tip at -300 (it collides with the steady frame at the old -700 / -640 parking); the bar tops and the bench at z -400 are clean with the old parking. Parking does not help the bench poses at z -250 and -150: those collide with the saddle's cross module, the cross slide and `xmod_arm` (saddle parked at -158) in every steady/tailstock parking tried, and z 0 is out of the arm's range. Those need the saddle parked elsewhere for sweeping or a restricted brush zone (OPEN_ITEMS.md). The poses at z -158 (cross slide top, turret top) were not rerun.
92. Saddle parking for the bench sweeps (2026-12-16, Joshua: park the saddle): with the saddle at zc -563 the brush poses at z -250 and -150 are clean (steady -450, tailstock tip -300, arm against everything). But that parking is not physically consistent: the saddle then overlaps the tailstock base (368,000 mm3) and the steady base, because both stand on the head side of it on the same bars (they cannot pass). Parking all three at the tail end also fails in the lathe check: with the saddle at -300 to -450, the steady at -620 to -700 and the tailstock tip at -500 to -640, the tailstock body touches the steady pads (2,900 mm3), the tailstock base hits `end_front` (1,600 to 4,000 mm3) and the steady clamp touches `chip_bin` (770 mm3 at -700). The old "steady -700, tailstock -640" parking used by `swing.py brushing` was only checked against the arm, so it is not valid either. No consistent parking set was found yet; not resolved.


93. Parking worked out (2026-12-16): extents along z measured from the parts: saddle with its conductor hanger zc-90..zc+101 (191 long), tailstock tip-307..tip (307 long; the tip must be at least -458 so the base clears `end_front`), steady z-40..z (40 long, clamp must stay above z -706 at the chip bin); bars end at z -770 and the chuck jaws at -30. The three cannot pass one another, so the order on the bars is fixed for each sweep. The arm body needs about 150 mm either side of the pose clear of the steady frame and the saddle, and the tailstock body is hit at z -250 and -400. Parkings found and checked clean (parts against each other and against the arm): bar tops z -400: saddle -150, tailstock tip -458, steady -300; chip bin z -715: saddle -550, tailstock tip -90, steady -404 (the steady at -80 hits the pickup worm); bench z -150: saddle -520, tailstock tip -100, steady -640. No consistent parking exists for the bench at z -400 and z -250: free bar length (about 740) is less than the 538 of parts plus the arm band, so those two bench strips are cleaned by hand at lockout (with the turret, chuck, cradle seats and so on), as are z 0 (out of range) and the unrerun z -158 poses. `swing.py brushing` now takes a per-pose parking table. The earlier steady -700 / tailstock -640 parking (and step 91's -450 / -300) were invalid: wrong order against the saddle, or the tailstock beyond the bed end.
94. Brush poses at the saddle (2026-12-17): with a valid parking (saddle -158, tailstock tip -458, steady -300; parts clean against each other) the brush poses "cross slide top" and "turret top" at z -158 both collide with the turret tower (`t_cpinion_module`, `t_bridge`, `t_cpinion`, 4,700 to 282,000 mm3): the tool body cannot reach those tops, as already noted in step 57. They stay hand-cleaned at lockout (step 80 decision) and are marked "no parking" in `swing.py`.
95. Swing overlaps with the turret modules explained and fixed (2026-12-17): the steady-stud and tailstock-tip poses in `swing.py` were run with the saddle at -330, so the arm reached over the saddle and hit the turret pinion modules (`t_cpinion_module`, `t_ipinion_module`) and `t_bridge`: a wrong test setup, not a design fault. The poses now use parkings with the three movables in a valid order (saddle zc, tailstock tip, steady z): studs (-150, -440, -300); tailstock tip -200 (-615, -200, -150); tip -350 (-150, -350, -300); steady -150 (-615, -200, -150); steady -700 (-150, -365, -680). All are clean except the steady -700 pose, where the fork tool's jaws touch the steady studs by 4,108 mm3 each (the grip closing on the stud, probably intended; the tolerance in `clash` only passes 1,700). The steady -520 pose is dropped: with the steady there no order of the three leaves room (saddle would sit on the chuck).
96. The steady -700 jaw contact of step 95 was a test mistake (2026-12-18): the pose was left at z -720 while the steady stood at -680 (the fork stands 20 behind the steady). With the pose at -700 the fork against the steady at -680 (saddle -150, tailstock tip -365) is clean. `swing.py` now takes the pose z from the steady's z (the pose is labelled "steady z -680"). All the default swing poses are clean.
97. Specs and plans for six more parts (2026-12-18): `xmod_arm`, `xmod_back`, `brk_plunger`, `brk_stand`, `ec_rod`, `det_bcap` now have spec and human plan files (the checkable plans already existed, plus new ones for `brk_stand`, `det_bcap`; all verify). MEASUREMENTS.md now counts 202 CadQuery part types (was 196). Still without spec and plan: `cluster`, `cross_cpl`, `det_brush`, `det_bspring`, `det_rblock`, `det_resistor`, `det_sleeve`, `detent_coil`, `detent_spring`, `ec_base`, `ec_chute`, `ec_coil`, `ec_leaf`, `ec_post`, `ec_yoke`, `jn_rail`, `pan_shim`, `shift_fork`, `shift_rod`, `shift_screw`, `tw_strip`.
98. Shifter parts counted (2026-12-18): `shift_fork`, `shift_rod`, `shift_screw` and `cluster` had checkable plans and specs only under their variant names (`shift_fork_a`, `shift_rod_ab`, `shift_screw_ab`, `cluster_a`), so the measurement tool skipped them; the default variant's files are now also stored under the base name (as `way_bar` does). The three shifter plans verify; the `cluster` plan was copied from `cluster_a` (verified earlier; a rerun timed out at 100 s). MEASUREMENTS.md now counts 206 part types. Still without spec and plan (17): `cross_cpl`, `det_brush`, `det_bspring`, `det_rblock`, `det_resistor`, `det_sleeve`, `detent_coil`, `detent_spring`, `ec_base`, `ec_chute`, `ec_coil`, `ec_leaf`, `ec_post`, `ec_yoke`, `jn_rail`, `pan_shim`, `tw_strip`.
99. Decisions of 2026-12-18 carried out: (1) the chuck key torque of 3 N.m is accepted (CHUCK.md); (2) plans written for the 17 wound, bought and small parts (stock springs, resistance wire, wound coils, stoneware, fibre, bronze strap), 224 part types now counted in MEASUREMENTS.md, each plan verified: `ec_chute` is split into two plates (`ec_chute` lo and hi), `jn_rail`'s checkable form is the fibre bar (the brass studs are bought rod, `make(*v[:4])` still builds the whole rail for `lathe.py` and `wire_route.py`), and the carbon buttons are a new part `ec_button` (leaf and post variants), taken out of `ec_leaf` and `ec_post`; (3) the contactor is redesigned for margin (CLUTCH.md "Contactor redesign for margin": 0.2 mm leaf, d0.9 brush spring about 6.4 N, 42-turn coil of d1.0 at 390 ampere-turns); the economiser and detent parts are clean against each other in the head frame. The module support taps are checked: the saddle's -x end face (x -100, y -135..-84, z -420..-240 at zc -330) is solid around both M5 taps (d10 envelope, 12 deep at y -111 and -101, z zc-84.5, 5.5 mm from the face edge, full material); the two M5 screws from the back plate into the arm end are now drawn (taps d4.2 x 12 in the arm end at y -66 and -50, d5.5 holes in the plate), both plans verify. The module housing's own two M5 taps (z +-25, y -78 final, 10 deep) are specified here only: the module is an envelope. The 75 unrouted wires stay unrouted (Joshua).
100. Arm and car details closed (2026-12-18, Joshua: finish those details): ARM.md section 26 (hand checks and specifications). Found and corrected: the old shrink-fit note said a 100 mm bore, the rim bore is 200 mm with a 9.5 mm wall under the tooth roots; interference 0.03 to 0.08 gives a slip torque of at least 380 N.m (4 times the limit) and a rim hoop stress under 40 MPa. The worm wheel's Lewis stress at the 175 N.m peak is 78 MPa even with two teeth sharing (156 with one), marginal for phosphor bronze: the turntable module's clutch is set to its rated 5.4 N.m (wheel torque 91 N.m), and section 25's 175 N.m is withdrawn (the 130 N.m heavy-friction end of the range must be avoided by the preload). The hob geometry is consistent (lead angle 18.43 equals the helix, rim root 0.125 mm deeper than nominal) but an indexed cut is not a generated one, so the mesh must be run in. Bench loading stated (rigid top, 0.35 MPa, rails flat to 0.3 mm). Eight home contacts decided (lift, boom, roll on circuit S; turntable, car ends, dock-seated direct); wire lists for the coupling, car shoe and the eight cone spigots (12 m); dock cradle contacts not needed (the dock plate has no cradle seat); module brackets specified (plate with four holes on the 70 square), not drawn; the latch drive limits the arm's payload at full reach to 45 kg. Nothing drawn changed, so no geometry checks were run.

101. Rim dowels and the car module bracket drawn (2026-12-19): four d6 x 30 dowels (`rim_dowel`, new) pin the turntable rim to the disc at r 100, angles 22.5/112.5/202.5/292.5; holes added to `turn_rim` and `turn_table` (plans verify: `turn_table` left 0.2, `turn_rim` left 0.1, one solid) and placed by `stations.arm_dock()`; ARM.md 26.2 now states the plan interference 0.06 to 0.12 mm (0.12 mm: 5.4 MPa, slip torque 760 to 1500 N.m, at least 8 times the 91 N.m clutch limit). New `car_mbracket` (steel L, 8 mm plates, 4 x d5.5 on the 70 square for the module, 2 x d9 for M8 into the frame end; frame taps not drawn) placed in `car.py`; plan verifies, no overlaps. Still undrawn: nut driver and key turner brackets, module corner bolt holes, stock trip contacts, cone spigot wires.
102. Module bolt holes drawn (2026-12-18): `modenv.mod_box`, the one definition of the 125 x 80 x 80 axis module envelope, now has the four d5.5 through holes along its length on the 70 x 70 square (MODULE.md mounting rule), so every module in the arm, car and lathe shows them (box volume 800,000 to 788,121 mm3, the four holes only; no new overlaps possible, since only material was removed). The holes line up with the `car_mbracket` holes (y 327 and 397, z +-35 about the module axis). The module's threaded ends and bolts are stock and not drawn.
103. Module mounts of the nut driver and key turner drawn (2026-12-18): the nut driver's module (shaft up) bolts straight to the underside of the gear block, so `drv_body` gets four M5 taps (d4.2 x 12) at x 127 and 197, y +-35 (plan verifies). The key turner's module stands 30 mm behind the block face, so the new `key_bracket` is a steel channel (8 mm plate against the module face with four d5.5 on the 70 square, 8 mm plate on the block face with four d9 for M8, two 8 mm webs, d28 bore on the key axis); placed in `keyturn.py`, plan verifies, no overlaps. Block taps for the key bracket are not drawn. The gripper's module (x 205..330) is 25 mm beyond the body end (x 180): its bracket is still open.
104. Gripper and spreader module bracket drawn (2026-12-18): new `grip_bracket`, a steel channel (8 mm plate on the body's +x end face with two d9 for M8, 8 mm plate against the module face with four d5.5 on the 70 square, two webs, d28 bore for the screw stub) closing the 25 mm gap between the body end (x 180) and the module (x 205). It serves the gripper and both spreader beams (same body and module); placed in `gripper.py`; plan verifies; `gripper.py` check clean at all jaw positions; tool stand seating clean. `spreader.py` shows overlaps for the steady beam at rot 180 between the beam (body, screw, jaw) and the turret pinion modules `t_cpinion_module` and `t_ipinion_module` (20,000 to 54,000 mm3); the bracket is not in any of them, so they are not from this step, but I have not traced them: checked next. M8 taps in the body are not drawn.
105. Spreader overlap traced (2026-12-18): the steady beam overlaps listed in step 104 were a test setup mistake, not a design fault: `spreader.py` ran with the saddle at its default zc -330, which is the steady's own place (z -300), so the beam's module hit the turret pinion modules `t_cpinion_module` and `t_ipinion_module` of the saddle. With the saddle parked as in step 91 (saddle zc -150, tailstock tip -458, steady z -300) both beams are clean at rot 0 and 180 and at all jaw positions. `spreader.py` now runs with that parking.
106. Car end contacts drawn (2026-12-18): `car_stop` got variants front and back with an 8 x 2 x 30 pocket in the trip face (x 26..34, z 45..75 above the bench); new `trip_leaf` (0.5 mm bronze 8 x 30) on `trip_fibre` (1.5 mm, insulates the leaf from the stop) lie in the pocket flush with the face, the pressed pose, and the car side frame end touches them at the travel limits (y_d -500 and 960; no overlaps). They are on the right-hand stops only: two contacts, one per end (ARM.md 26.5). All plans verify (`car_stop`, `:front`, `:back`, `trip_leaf`, `trip_fibre`). The free (bowed 2 mm) pose, the M3 screw and the wire are not drawn. Six of the eight arm contacts stay stock and undrawn.
107. Turntable home contact drawn (2026-12-18): new `home_pin` (brass d6 x 14.3, six pressed into a new blind d6 x 6 hole in the top of `turn_rim` at r 105, angle 180; `turn_rim` plan re-verified: left 0.1, wrongly cut 0.2, one solid), `home_post` (steel L: foot on the deck edge with two d6.5 for M6, post 2 mm off the rim teeth, arm over the rim top 1 mm outside the drum wall) and `trip_leaf`/`trip_fibre` variants short (10 long). The pin top touches the leaf (pressed pose) once per turn, closing the contact. Placed in `stations.arm_dock()`; no overlaps with the arm base, deck, table, rim, drum, collector or drive; `stations.py` and `arm.py` (8 poses) clean. All plans verify. I did not rerun `swing.py pickups` (it exceeds 10 minutes); the post is within r 125 of the axis, under the column base (z 212) and far inside the boom's 610 minimum reach, so no swing pose should reach it. Five arm contacts remain stock and undrawn (lift, boom, roll, dock seated).
108. Dock-seated contact drawn (2026-12-18): `park_hook` got variant `contact` (pocket 8 x 30 x 1.5 under the arm, over the wheel tread), used for the hook at y_d -290; a `trip_fibre` strip fills the pocket and a `trip_leaf` hangs 0.5 below the arm, 0.5 mm over the tread (drawn flat; the spring bows it onto the tread when the wheel is under the hook, within about 15 mm of the dock position). Correction of ARM.md 26.5: the trip is the wheel, not the car tie (the hooks are 400 mm from the ties). No overlaps with the wheel, rail, car or hook; plans verify (`park_hook`, `park_hook:contact`). Four arm contacts remain stock and undrawn (lift, boom, roll; and none else of the eight: car ends 106, turntable 107, dock 108).
109. Lift, boom and roll home contacts drawn (2026-12-18): new `home_stud` (fibre d12 x 29) with a `trip_leaf` short on its end: on the column base at (-60, 35) (the carriage underside, z 55 at lift 0, is 0.5 above the leaf), and on the boom flange face at (y 0, z 200 above the carriage mid-height 45) with the ram foot 0.5 from its leaf at ext 0. Roll: `home_pin:roll` (d6 x 5.5) in a new blind d6 x 5 hole in the top of `wrist_head` at r 65, angle 90 (plan verifies), under a `trip_leaf` short on a `trip_fibre` short hung under the `rl_bracket` plate (0.5 mm clearance); the pin is under the leaf at the roll angle that is called roll zero. No overlaps at lift 0/250/500 with ext 0/160/320 (checked pairwise against the column and boom); the full `arm.py` pose set (lift 0/205/500, tool poses with roll 0/45/90, reach poses) is also clean. All eight arm contacts are now drawn; they are flat (open) in the drawing, with the 2 mm bowed free pose of the leaf not drawn. M5 screws, M6 and M8 taps and all wires stay stock or undrawn.
110. Station cone wires and terminal strips drawn (2026-12-18), with a correction of ARM.md 26.6: there are two stations (in and out), so four cone wires, not eight (and not 12 m). The cone's M4 tap is now radial (3 mm above the spigot end, from the -x side; `seat_cone` and its plan changed, still verifies; the old vertical tap would have put the lug in the bench), `st_sleeve` is 4 mm shorter at the bottom (tube z -8..-2) and `station_plate` has an 8 x 4 groove in its underside from each cone hole to the -x edge (plan verifies). New `stn_strip` (fibre bar 12 x 6, 340 long, short variant 140; two M5 holes, two d4.5 terminal holes) lies on the bench beside the plate edge; two d1.0 wires (routed tubes from `wire_route.tube`, about 0.1 m) run from the spigots through the grooves to its terminals. `station()` in `stations.py` places them for both sizes; no overlaps; `stations.py` checks clean; cradle seating gaps remain 0.0. The cone is also the tool-stand and coupling cone (same part), so the radial tap now shows there as well. Still stock/undrawn: the wire runs from the strips to the controller, the M4 lugs and terminal studs and nuts.
111. Car wires drawn (2026-12-18): eight d1.0 conductors as routed tubes in `car.py` (`car_wire_post0..3`, `car_wire_mod0..3`): four from the shoe's brush leads (pitch 9 at x 185.5 to 212.5, ASSUMED: the brush bar geometry is not read for lead positions) out of the -y side of the shoe, up the side of the middle tie and over its top (heights -50, -53, -56, -59 below the plate top, y offsets 3 apart) to the lower ends of the four dock posts, 0.24 to 0.30 m each; four straight along y under the ties at z -127 to the module's -y face, 0.31 m each. The assignment of wires to posts and heights was found by searching all 576 combinations for those with no wire closer than 2.2 mm to another; the shortest passing one (wire i to post i, heights in order) was taken. This checks the four post wires against each other only; against the car and dock the overlap check is clean. No overlaps with the car, the dock or the module (the lead ends touch the shoe). Coupling wires (tool coupling to the wrist pin bore, 0.35 m) stay undrawn: they run inside the d10 holes through the cover and wrist head and the radial d5 holes to the rings, a hand job. Clips, lugs and terminals are stock.
112. Taps drawn (2026-12-18): the "taps not drawn" notes of steps 99 to 109 are closed for the parts that carry them: `car_beam` two M8 (d6.8 x 10) at its y -320 end for the module bracket (so the left frame carries unused ones too; 10 deep, 2.5 mm of wall left to the d35 bearing bore), `key_body` four M8 (d6.8 x 14) in the lower block's rear face, `grip_body` two M8 (d6.8 x 8) in the end wall (10 thick), `turn_deck` two M6 (d5 x 10) in the edge at angle 180 for the home post, `col_base` one M5 (d4.2 x 10) for the lift stud, `boom_flange` one M5 (d4.2 x 8) for the boom stud. All six plans verify. Not drawn: M4 lugs and terminal studs, M3 leaf screws, bench screws and bench holes (the bench is not designed), clips, and the module's own taps (the M5 holes in the module housing are through holes, step 102, with its end plates specified in MODULE.md).
113. Final swing checks (2026-12-18): `swing.py pickups` (all six stands and the brush stand) and `swing.py` (default poses: tailstock and steady studs at the valid parkings, drivers, key turner) rerun after steps 100 to 112: every pose in range with no overlaps. The pose `tailstock tip -200` stays an invalid parking by design (step 95).

114. Full `lathe.py` overlap run after steps 90 to 113: no overlaps at any checked pose (log read to the end of the saddle sweep). Tried drawing the four tool-coupling wires (contact pins to wrist collector rings); the first layout collided with the wrist pin and a ring, so I reverted it: `arm.py` is unchanged. These four wires (about 0.35 m, d1.0 insulated) stay hand work at assembly.
