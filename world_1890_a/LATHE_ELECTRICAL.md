# Lathe electrical list: loads, sensors, interlocks (v1, 2026-12-12)

The spec asks for "schematic and wiring list: motors, clutches, steppers, sensors, chuck actuator, interlocks, connection to the controller". This is the list, read off the mechanical design (DRIVES.md, MACHINES.md, MOTOR.md, MODULE.md, README steps 1 to 20). It is **not a schematic**. Anything marked ASSUMED has no source in the design yet. The arm and rail car are in INTERFACE.md.

## 1. Loads (what the controller switches)

| # | Load | Qty | Supply | Controller sees | Source | Notes |
|---|---|---|---|---|---|---|
| 1 | Main motor, armature | 1 | 110 V DC, 10.1 A (rated), reversing | on, off, direction, speed step | MOTOR.md | 750 W at 1000 rpm; speed range 500 to 1500 rpm ASSUMED |
| 2 | Main motor, field | 1 | 110 V DC, 0.12 A | on, field steps for speed | MOTOR.md | two contactors for direction, one for field |
| 3 | Spindle shifter module (jackshaft cluster) | 1 module | 24 V, 1.4 A + clutch 0.1 A | pulses (position), two end contacts not yet drawn | `shifters.py` tag s | high (100 to 300 rpm) at cluster 0, low (33 to 100) at cluster +22 mm; replaces two clutches (CLUTCH.md) |
| 4 | Thread gearbox shifter modules | 2 modules | 24 V, 1.4 A + clutch 0.1 A each | pulses | `shifters.py` tags a, b | stage A: three positions 0, 14, 28 mm (1:1, 3:4, 11:7); stage B: 0 or 14 mm (48:48, 32:64); replace five clutches |
| 5 | Lead screw drive selection | 3 drives | | | DRIVES.md | thread train (dog clutch), stepper, rapid from the motor: the clutch design (item 2 of the open list) is not drawn, so its coils are not counted |
| 6 | Carriage axis module | 1 | 24 V, 1.4 A + clutch 0.1 A | pulses | MODULE.md | the "stepper" of DRIVES.md; 0.01 mm per step needs a reduction (not designed) |
| 7 | Thread pickup module | 1 | 24 V | pulses | DRIVES.md | shifts the lead screw up to 2 mm; 4:1 reduction not designed |
| 8 | Cross slide module | 1 | 24 V | pulses | DRIVES.md | 0.005 mm per step; mount not drawn |
| 9 | Turret index drive | 1 | 24 V | pulses or a position contact | README step 4 | not designed |
| 10 | Turret clamp nut drive | 1 | 24 V | torque limit | README step 4 | not designed |
| 11 | Turret index pin lever | 1 solenoid | 24 V | on/off | README step 4 | not designed |
| 12 | Half-nut cam, by a bed rod | 1 module | 24 V | pulses (621 for the 172 degrees of rod) | `halfnut.py` | module `hn_module` fixed at the tail end of the bed; no power on the carriage (section 5) |
| 13 | Chuck detent | 1 solenoid | 24 V, 4 A for up to 60 s (CLUTCH.md) | on/off | README step 2 | drawn parts: `detent_bracket`, `detent_plunger`; coil not drawn |
| 14 | Chuck key | by the arm | | | ARM.md | the arm's key turner works the worm; the lathe has no key motor |
| 15 | Tailstock and steady rest | by the arm | | | README step 15 | moved and clamped by the arm; no lathe actuator |

Totals with item 5 open: **no clutches (replaced by shifter modules, 2026-12-12), up to 10 module instances (3 and 4 above, 6, 7, 8, 12 and up to three of 9 to 11), 2 or 3 solenoids, 1 main motor.** The shifter modules sit on the gear plates (`shifters.py`: bracket and two posts each); each shift takes about 10 s.

## 2. Sensors and what they do

Sensing is touch and limit contacts (spec); every circuit is a contact closure read by the controller's magnetic counters or relay inputs.

| # | Sensor | Qty | Why | Source |
|---|---|---|---|---|
| S1 | Touch probe (probe holder on the turret) | 1 | find a surface, find the thread groove (pickup), measure the work; work is grounded through the chuck, so the probe circuit closes on contact | README step 4 |
| S2 | Carriage end limits | 2 | head end near the jaws (zc -158, parting station -159), tail end 620 for the spindle bore | README steps 4, 8 |
| S3 | Carriage position (pulse count from item 6) | 1 | count only; home from S2 | |
| S4 | Cross slide limits | 2 | cross range -60 to +70 | `lathe.py` |
| S5 | Pickup shift limits | 2 | +-2 mm | README step 14 |
| S6 | Turret station contacts | 4 or 1 | which holder is at the work; or one home contact and counting | README step 4 |
| S7 | Half nut closed, open | 2 | confirm before a thread pass (a closed half nut and a stepper drive must never run together) | not designed |
| S8 | Chuck jaw size | 0 | none: measured with the probe | README step 2 |
| S9 | Spindle turns | 1 per 1 or n | needed only to start a thread at the right angle; the thread train is positive, so only the probe phase search needs it | DRIVES.md |
| S10 | Spindle speed | 0 | read from the motor and the clutch choice | |
| S11 | Cradle seated (input and output stations) | 2 or more | README step 13 says nothing senses it; add a contact per cradle | README step 13 |
| S12 | Seen by the arm | | arm touch search of studs, bolt heads, key slot | INTERFACE.md |

## 3. Interlocks (what must never happen together)

0. Shifters move only at standstill (sliding gears; the screw is self-locking, no holding current: CLUTCH.md). If the first push meets tooth on tooth, the controller turns the drive a few degrees and tries again.
1. Spindle cluster: one position at a time by construction (one cluster, one screw); nothing to interlock except standstill.
2. Thread gearbox: each stage is always in one of its positions (by construction); when the lead screw is on the stepper or the rapid drive the gearbox may stay where it is.
3. Lead screw: one of three drives. The half nut must be closed for any of them to move the carriage.
4. Turret indexing: only with the carriage clear and the cross slide out (sweep radius 76 mm, README step 4), and not while the spindle turns.
5. Chuck key: spindle stopped, detent in, arm key turner docked; detent must be released before the spindle turns.
6. Arm docked or working at the lathe: spindle off, shifters stopped, carriage and cross at their stops.
7. Limits: S2, S4, S5 cut their module's armature supply in the approaching direction (a diode steers the reverse), not only the controller's input.
8. Spindle motor: direction contactors cannot both close (mechanically interlocked pair).

## 4. Wiring: counts and the carriage conductor (decided 2026-12-12: conductor bars)

By the 2026-12-10 rule there are no flexing cables, so the carriage gets its power and signals from conductor bars along the bed, with sliding shoes (the rail car's design: `cond_strip`, `cond_bar`, `brush_bar`).

- **Drawn** (`carriage_power.py`): backing plate `cb_back` on three `plate_foot` angle feet, on the -x side of the bed (x -159 to -149, 760 long); two `cond_strip` (42 wide, four grooves each) with eight `cond_bar` (brass 6 x 2.5), face at x -141; two shoes (`brush_bar` "shoe_boom": four carbon brushes each at the bar pitch of 9), carried by a hanger `cb_hanger` bolted to the saddle's -x face (two M5 in new tapped holes in `saddle`). Shoe tips 2.5 mm off the bars. No overlaps at the carriage ends or middle, cross slide from -60 to +70, with the tailstock or the steady rest (the steady base ends 6 mm from the strips).
- **Eight circuits**: strip B (lower): 1 +24 V, 2 0 V (common; the work is grounded through the chuck, so probe and contact returns go here), 3 armature +, 4 armature -; strip A: 5 select pulses, 6 clutch and solenoid feed, 7 pulse and contact sense, 8 touch probe.
- **Selector (decided and drawn 2026-12-12: ratchet stepping switch, `selector.py`).** Decision: no extra bars. The earlier claim that shaped turning needs two more bars was wrong: the carriage's own module is on the bed (fixed wiring), so the cross slide armature on bars 3 and 4 can stay selected while the bed module drives the carriage.
- **Why only eight.** The carriage carries three or four modules and a solenoid; one wire each would need about 16 bars. The assumed way to cut that is a stepping selector on the carriage (a Strowger-type rotary line switch, 1891, advanced by pulses on bar 5) that connects the armature pair, clutch feed and sense line to one load at a time. **The selector is not designed**, nor are the contacts it switches; counting it as one more part family of about 5 types. A load that is not selected is not driven, so two carriage axes never move at once (shaped turning with the cross slide and carriage together needs both, so it would need a second armature pair: 2 more bars).
- **Current**: one module takes 1.4 A and the clutch 0.1 A; a carbon brush d10 carrying 1.4 A is about 0.02 A/mm2. Pulses of 600 per second through one sliding carbon brush on brass are the weak point (noise, wear ignored in World 1890 A); signal bars 5, 7 and 8 might need two brushes in parallel.
- **Fixed on the bed or headstock** (no moving wires): main motor, the 7 clutches (coils on stationary brackets, only the toothed armatures turn), carriage axis module, pickup module, chuck detent, half-nut module.
- **Controller lines**, rough: outputs 3 (motor direction and field) + 7 (clutches) + 2 per bed module (3 modules: carriage, pickup, half nut = 6) + 8 carriage bar drives + solenoid; inputs about 15 contacts plus pulse counters (carriage, pickup, half nut, selected carriage load, spindle).

## 5. Half-nut actuator: a rod along the bed (decided 2026-12-12)

Drawn in `halfnut.py`; parts `hn_rod`, `hn_pinion`, `hn_coupling`, `hn_carrier`, a gear-cut `half_nut_cam` and holes in `screw_bracket`, `bed_end_plate` and `apron`.

- A module at the tail end (face z -828) turns a d8 rod (712 long, x 28.1, y -173.1) through plain holes in the tail end plate and both screw brackets, ending in the head bracket. A pinion (16 teeth, module 1, 5 wide) slides on the rod, held in a slot of a carrier bolted to the apron's +z face, and turns the cam (now 46 teeth) through 60 degrees: 172.5 degrees of rod, 621 pulses.
- No overlaps at the head limit, middle and tail limit of the carriage with the cam closed and open (pinion phase meshed at both), nor with the tailstock or steady rest. The rod passes a notch cut in the apron corner.
- Loads (hand estimates): cam torque 1 N.m to turn (guess), 0.2 N.m to hold against thread thrust: tooth force 43 N, bending about 30 MPa; rod 0.35 N.m, shear 3.5 MPa, windup 0.45 degrees. The module's slip clutch holds the closed position; with no power the nut opens (safe). The planetary train does not lock.
- **Weak points:** the pinion's neck wall is 2.9 mm at the bore (less at the flat, not drawn); the cam's tooth roots (r 21.75) lie 1.25 mm outside its spiral slots (r 20.5); the flat that keys the pinion is only in the spec; the rod is unsupported for 560 mm between the tail bracket and the head bracket (sag from its own weight is under 0.1 mm, hand estimate); the pinion head clears the head bracket by 9 mm at the carriage's head limit.

## 5a. Carriage selector (decided and drawn 2026-12-12)

A plate (`sel_plate`, 120 x 100 x 6) bolted to the saddle's -x face by two M5 (tapped holes at z zc-10 and zc+20, y -125) carries: a shaft with a 12-tooth ratchet wheel (`sel_wheel`, 30 degrees a step), four contact banks (`sel_bank`; fibre ring, five brass M3 contact screws at r 20, 30 to 150 degrees, home at 0 degrees has none), four spring-bronze wipers (`sel_wiper`) on fibre sleeves (`sel_sleeve`), three stand-off rods (`sel_post`), a step magnet and a release magnet, and a return spring. Stack height 32 mm; the unit reaches x -132 (bar faces at -141, shoes at -138 to -124 in other places). `carriage_power.py` includes it: no overlaps at the nine carriage and cross positions or with the tailstock.

- **Levels:** 1 armature +, 2 armature -, 3 clutch and solenoid feed, 4 sense (bars 3, 4, 6, 7). Position 0 home (nothing selected); 1 cross slide module, 2 turret index drive, 3 clamp-nut drive, 4 index pin solenoid, 5 spare; 6 to 11 have no contacts (11 for later).
- **Bar 5 carries both pulses:** a positive pulse steps (one step per pulse, about 20 ms), a negative pulse releases to home (a diode in series with each magnet). Reaching position k takes k pulses; the controller counts them and checks the sense bar.
- **Magnet sizing (hand):** a 2 mm armature gap behind a 5:1 lever gives the 10 mm pawl stroke at the wheel rim (r 20 x 30 degrees = 10.5 mm); about 5 N at the armature is needed against the spring, which a core of 12 mm2 at 1 T gives with 1800 ampere-turns, about 0.5 A at 24 V for 20 ms a step. Return by a spring released by the release magnet.
- **Not drawn:** the pawls, the armature levers and their pivots, the return spring's real shape (envelope ring only), the two magnets (28 x 40 x 22 envelopes), the wiring from the four banks and the shoes, the fibre tubes between banks. The pawl kinematics are **not checked**: the layout above (levers, pawl at the bottom of the wheel) is intent only.
- **Weak point:** contact wear and noise at the wiper tips (ignored in World 1890 A); one wiper per level.

## 6. Open

Clutch designs and their coil data (items 3, 4, 5); the selector's pawls, levers and magnets (section 5a); items 9 to 11 (turret drives); S11 cradle contacts; wiring of the main motor starter and the controller's counters (G1, not part of the lathe).
