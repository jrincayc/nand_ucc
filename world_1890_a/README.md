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

