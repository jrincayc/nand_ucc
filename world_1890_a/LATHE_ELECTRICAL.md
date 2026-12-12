# Lathe electrical list: loads, sensors, interlocks (v1, 2026-12-12)

The spec asks for "schematic and wiring list: motors, clutches, steppers, sensors, chuck actuator, interlocks, connection to the controller". This is the list, read off the mechanical design (DRIVES.md, MACHINES.md, MOTOR.md, MODULE.md, README steps 1 to 20). It is **not a schematic**. Anything marked ASSUMED has no source in the design yet. The arm and rail car are in INTERFACE.md.

## 1. Loads (what the controller switches)

| # | Load | Qty | Supply | Controller sees | Source | Notes |
|---|---|---|---|---|---|---|
| 1 | Main motor, armature | 1 | 110 V DC, 10.1 A (rated), reversing | on, off, direction, speed step | MOTOR.md | 750 W at 1000 rpm; speed range 500 to 1500 rpm ASSUMED |
| 2 | Main motor, field | 1 | 110 V DC, 0.12 A | on, field steps for speed | MOTOR.md | two contactors for direction, one for field |
| 3 | Spindle clutches (jackshaft) | 2 | 24 V, ASSUMED 1 A | one coil each | DRIVES.md | high (100 to 300 rpm), low (33 to 100); never both |
| 4 | Thread gearbox clutches | 5 | 24 V, ASSUMED 1 A | one coil each | `gearbox.py` | stage A: 3 (1:1, 3:4, 11:7), stage B: 2 (48:48, 32:64) |
| 5 | Lead screw drive selection | 3 drives | | | DRIVES.md | thread train (dog clutch), stepper, rapid from the motor: the clutch design (item 2 of the open list) is not drawn, so its coils are not counted |
| 6 | Carriage axis module | 1 | 24 V, 1.4 A + clutch 0.1 A | pulses | MODULE.md | the "stepper" of DRIVES.md; 0.01 mm per step needs a reduction (not designed) |
| 7 | Thread pickup module | 1 | 24 V | pulses | DRIVES.md | shifts the lead screw up to 2 mm; 4:1 reduction not designed |
| 8 | Cross slide module | 1 | 24 V | pulses | DRIVES.md | 0.005 mm per step; mount not drawn |
| 9 | Turret index drive | 1 | 24 V | pulses or a position contact | README step 4 | not designed |
| 10 | Turret clamp nut drive | 1 | 24 V | torque limit | README step 4 | not designed |
| 11 | Turret index pin lever | 1 solenoid | 24 V | on/off | README step 4 | not designed |
| 12 | Half-nut cam | 1 | 24 V | on/off or pulses | README step 3 | not designed (see section 5) |
| 13 | Chuck detent | 1 solenoid | 24 V | on/off | README step 2 | drawn parts: `detent_bracket`, `detent_plunger`; coil not drawn |
| 14 | Chuck key | by the arm | | | ARM.md | the arm's key turner works the worm; the lathe has no key motor |
| 15 | Tailstock and steady rest | by the arm | | | README step 15 | moved and clamped by the arm; no lathe actuator |

Totals with item 5 open: **7 clutches, 4 module instances (6, 7, 8 and one of 9 to 12 if a module is used), 2 or 3 solenoids, 1 main motor.** Item 9 to 12 may use a module each; counting all four gives 7 module instances.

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

1. Spindle clutches: high and low never both on (they drive the same jackshaft at two ratios). Hardware, not software: a relay that opens one coil when the other is on.
2. Thread gearbox: exactly one stage A and one stage B clutch for a thread; none at all when the lead screw is on the stepper or the rapid drive.
3. Lead screw: one of three drives. The half nut must be closed for any of them to move the carriage.
4. Turret indexing: only with the carriage clear and the cross slide out (sweep radius 76 mm, README step 4), and not while the spindle turns.
5. Chuck key: spindle stopped, detent in, arm key turner docked; detent must be released before the spindle turns.
6. Arm docked or working at the lathe: spindle off, clutches off, carriage and cross at their stops.
7. Limits: S2, S4, S5 cut their module's armature supply in the approaching direction (a diode steers the reverse), not only the controller's input.
8. Spindle motor: direction contactors cannot both close (mechanically interlocked pair).

## 4. Wiring: counts

Moving parts and how they are fed. By the 2026-12-10 rule there are no flexing cables; the carriage and turret carry modules, so they need power and signals.

- **Carriage (saddle) carries**: cross slide module (6 or 8), half nut actuator (12), turret items (9 to 11), probe (S1), cross limits (S4), turret contacts (S6), half nut contacts (S7). That is 4 power loads and about 12 signal contacts on a part that moves 460 mm.
- **How it gets them: not designed.** Candidate: the rail car's conductor bar and brush shoe design (`cond_bar`, `brush_bar`, `cond_bracket`) run along the bed behind the rear way bar: 2 power bars (24 V, 0 V), 1 common return for the contacts, plus one signal bar per contact is too many. Contacts would need a multiplexer on the carriage (a motor-driven commutator selecting one signal at a time) or a few sliding contact rows with coded pulses. This is the largest open item in the lathe's wiring and should be decided with the computer design (G1).
- **Fixed on the bed or headstock**: main motor, 7 clutches (coils on stationary brackets; the toothed rings turn), spindle sensor, carriage limits, pickup module, carriage axis module, chuck detent.
- **Clutch coils on rotating shafts**: the design avoids slip rings by keeping coils stationary and turning only armatures; the gear plates carry fixed coil brackets (not drawn).
- **Controller lines** (inputs/outputs), rough: outputs 2 (motor direction) + 1 (field) + 7 (clutches) + 3 to 7 (module run, 24 V reversing each: 2 lines per module = 14) + 3 solenoids; inputs about 20 contacts + pulse counters (carriage, cross, pickup, spindle).

## 5. Half-nut actuator: what space allows (open)

The cam ring (48 mm, 5 thick, 60 degrees of travel, about 0.2 N.m to hold against thread thrust, perhaps 1 N.m to turn) sits on the +z face of the apron between the way bars (80 mm), under the saddle (-135) and above the bed spacer (-188). That is a pocket 80 wide, 53 tall, and the head screw bracket stops it at 23 mm ahead of the cam when the carriage is at its head limit, and the tail bracket at 10 mm behind at the tail limit. **No carriage-mounted solenoid or module fits** in that pocket. Options (decision needed):
  1. A bed-mounted drive: a rod along the bed at x +32 (between the ring and the bar), turned by a module at the tail end, with a pinion on a sliding sleeve at the apron driving teeth cut in the ring rim. 1 rod, 1 pinion sleeve, ring with teeth, hole through both screw brackets, 1 module. Power stays on the bed.
  2. The arm closes and opens the half nut with its key turner at a socket on the saddle front, and a detent holds the cam (0.2 N.m). No lathe actuator, but the arm has to be at the lathe for each thread pass, and cannot be at the same time as the arm's other work.
  3. Drop the bed spacer (80 x 12 x 30) and hang a solenoid-lever under the apron, 48 mm tall, from y -188 to -236. Costs bed stiffness (the spacer ties the bars between the end plates).
  Recommendation: option 1.

## 6. Open

Clutch designs and their coil data (items 3, 4, 5); carriage wiring (section 4); item 9 to 12 design; half-nut actuator (section 5); S11; wiring of the main motor starter and the controller's counters (G1, not part of the lathe).
