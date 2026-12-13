# Drive train

Numbers: `python tools/drives.py`. Every input marked ASSUMED there is a guess to be checked.

## Spindle

33 to 300 rpm, accepted 2026-12-04, and drawn: `cadquery/spindle_drive.py`.

motor (ASSUMED 500 to 1500 rpm) - belt 45:225 - countershaft - gears 48:48 or 24:72 (module 2,
20 wide) - jackshaft - flat belt 100:100 - spindle. A sliding two-gear cluster on the
jackshaft (decided 2026-12-12, CLUTCH.md), moved 22 mm by a fork on a screw from a shared axis module, gives 100 to 300 and 33 to 100 rpm. The countershaft gears now sit 44 apart (z 220, 264).

- The sliding gears carry the 35 N m on teeth, key and keyway; no clutch is left. Shifts happen at standstill only.
- Gear tooth load is about 490 N; strength and wear are not properly analysed.
- The 225 pulley is limited by the lathe's own 240 swing, and is held on an arbor to turn it.
- Drawn 2026-12-12 (`spindle_drive.py`, `motor_mount()`): the 750 W motor (d260 x 172, 24 kg; envelope only) and its mount, and belt tensioning for both belts. Not designed: guards, lubrication.

### Motor mount and belt tension

- **Where.** The motor's shaft is at x 590, y -49.8 and the body lies on the **+z side** (z 403 to 575), with the shaft pointing back to the pulley plane at z 360 to 400. My first position (body at z 185 to 357, x 700) landed inside the input station (x 620 to 820, z 40 to 380); the old assumed position (y -150) also put a d260 body 40 mm below the bench.
- **Cradle.** Two V blocks (`mot_vee`, 120 degree included angle, faces planed on the shaper with the vise tilted 30 degrees), a hold-down bar over the motor top (`mot_clamp`, two M16 studs of bought rod), all on a sled (`mot_sled`, 400 x 30 x 175, four slots, 43 mm of travel). A flat V needs no bore: the d260 would not swing on the lathe (240).
- **Motor belt tension.** Pull rod M16 (bought) through a post (`mot_post`, "pull" variant), nut on the far side; the sled slides on the bench. Centre distance 200 mm nominal, up to 243 mm; wrap on the small pulley 127 degrees; belt length about 866 mm.
- **Flat belt tension.** The whole gear plate unit slides 30 mm along x on slotted feet (`plate_foot`, variant "slot", two slots each 30.5 travel), pushed by an M12 screw in a post (`mot_post`, "push" variant, two of them, one per plate). That changes the spindle belt centre distance by 28 mm and the motor belt by 30, which the motor sled takes up.
- **Belt loads (hand estimates, leather 5 thick, mu 0.3 ASSUMED).** Motor belt: effective pull 7.16 N.m / 22.5 mm = 318 N on 40 width (8 N per mm, inside the 6 to 10 of the spindle belt); tight side about 660 N, 3.3 MPa. Spindle belt at its 35 N.m limit: 700 N effective, tight side about 1150 N on 68 wide: 3.4 MPa. Both are at the top of what leather is usually loaded to; the spindle belt, not the motor, is what limits the cut (as accepted on 2026-12-04).
- **Mass.** Sled 10.3 kg, each V block 4.9 kg, bar 2.6 kg, post 1.1 kg.
- **Checks.** No overlaps of the mount with the lathe, gearbox, spindle drive or (by `stations.py`) the stations and dock; with the drive slid 30 and the motor 43 outward, the only clashes are the fixed flat-belt loop (drawn at the nominal length) and the sled against the pull post, which moved 60 farther out.
- **Not done.** Guard over both belts; motor wiring (LATHE_ELECTRICAL.md); the 24 kg is a lower bound (MOTOR.md), so the V blocks and sled are sized with room but not analysed.

## Lead screw: three drives, one at a time

1. **Thread train** from the spindle gear, positive (gears and dog clutch). Needed because a
   stepper cannot follow a thread: 4 mm pitch at 50 rpm is 333 steps/s against an assumed 50.
2. **Stepper** through reduction, 0.01 mm per step: positioning, fine feed, and shaped turning.
3. **Rapid** from the motor: 462 mm in 35 s instead of 15 minutes by stepper.

Return after a thread pass: keep the train engaged, withdraw the tool, reverse the motor.

## Thread train

Accepted 2026-12-04 and drawn: `cadquery/gearbox.py`. Spindle gear (40) - idler (30) - input (40),
then stage A, then stage B on the drive shaft. Two sliding clusters (stage A 63/72/49, stage B 48/64 teeth) moved by fork and screw, two shared axis modules.
Drivers are fixed at pitch 42 (A, z 314, 356, 398) and 28 (B, z 430, 458); the clusters have pitches 28 and 14. Module 1.5, 20 degree.

| stage A (63:63, 54:72, 77:49) | stage B 48:48 | stage B 32:64 |
|---|---|---|
| 1:1 | 4 mm | 2 mm |
| 3:4 | 3 mm | 1.5 mm |
| 11:7 | 6.2857 mm (worm, +0.04 %) | 3.1429 mm (not used) |

The drive shaft turns the same way as the spindle.

## Cross slide and shaped turning

Stepper on the cross screw, 0.005 mm radial per step. With the stepper on the lead screw the
controller can step both together, which turns the 60 degree centre points (about 52 s a pass,
steps within 0.01, then lapped). This settles the missing taper slide.

## Thread pickup

The lead screw is shifted endways, up to 2 either way, by an M30x1 sleeve in the head bracket,
turned through gears 28:36. A bronze-tipped screw presses the sleeve sideways to take up thread
play. 0.005 of shift is 1.8 degrees of sleeve, 1.4 degrees at the pinion: the stepper needs a
reduction (about 4:1 or more, depending on its step), not yet designed. Nor is its mount.

## Stepping rate with relays

50 steps/s is 20 ms a step. Relays commonly take several ms to tens of ms to operate (from memory;
not checked against 1890s hardware), so a step that waits on a chain of relays may not fit. One
option: a motor-driven commutator times the solenoid pulses and relays only gate them.

## Drill grip (open item from the fixes)

A 26 drill needs about 17 N m; two M8 screws on its 16 shank hold about 24. Too little margin.
Done as a tooling rule: grind a flat on each large drill shank (16 shank), under one holder screw.
The drills are bought tools, so no part geometry changes.

## New part types, rough guess

Motor mount, countershaft and bearings, two pulleys, gearbox plates, shafts, gears, clutch dogs,
lead screw selector, stepper reductions: about 20 to 30, on top of the 61 designed.
Electromagnetic clutches and steppers are counted in the shared axis module and motor designs.
The shared module is not designed, so its stepping rate and clutch torque are assumptions.
