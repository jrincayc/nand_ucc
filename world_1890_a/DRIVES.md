# Drive train

Numbers: `python tools/drives.py`. Every input marked ASSUMED there is a guess to be checked.

## Spindle

33 to 300 rpm, accepted 2026-12-04, and drawn: `cadquery/spindle_drive.py`.

motor (ASSUMED 500 to 1500 rpm) - belt 45:225 - countershaft - gears 48:48 or 24:72 (module 2,
20 wide) - jackshaft - flat belt 100:100 - spindle. Two toothed electromagnetic clutches on the
jackshaft give 100 to 300 and 33 to 100 rpm.

- The clutches must hold about 35 N m. The 60 x 20 envelope and that capacity are both ASSUMED.
- Gear tooth load is about 490 N; strength and wear are not properly analysed.
- The 225 pulley is limited by the lathe's own 240 swing, and is held on an arbor to turn it.
- Not designed: motor and its mount, belt tensioning (both belts), guards, lubrication.

## Lead screw: three drives, one at a time

1. **Thread train** from the spindle gear, positive (gears and dog clutch). Needed because a
   stepper cannot follow a thread: 4 mm pitch at 50 rpm is 333 steps/s against an assumed 50.
2. **Stepper** through reduction, 0.01 mm per step: positioning, fine feed, and shaped turning.
3. **Rapid** from the motor: 462 mm in 35 s instead of 15 minutes by stepper.

Return after a thread pass: keep the train engaged, withdraw the tool, reverse the motor.

## Thread train

Accepted 2026-12-04 and drawn: `cadquery/gearbox.py`. Spindle gear (40) - idler (30) - input (40),
then stage A, then stage B on the drive shaft. Five toothed electromagnetic clutches (shared design;
envelope 60 x 20 ASSUMED). Module 1.5, 20 degree.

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
