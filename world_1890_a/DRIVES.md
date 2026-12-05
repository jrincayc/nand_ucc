# Drive train: proposal for review (nothing here is drawn yet)

Numbers: `python tools/drives.py`. Every input marked ASSUMED there is a guess to be checked.

## Spindle (corrected; awaiting decision)

The first version was wrong: a motor with a 3:1 speed range and two ratios 4:1 apart does not give
12:1. It leaves a gap, and contiguous ranges reach only 9:1.

Proposed instead: two ratios 3:1 apart, giving 33 to 300 rpm. This stays within carbon tool steel
speeds at all diameters to 95 (small work is merely slower), matches the 300 rpm at which the
stepper can still feed 0.1 mm per turn, and adds no parts. The alternative, 15 to 400 rpm, needs a
second two-ratio stage.

The 100 mm spindle pulley passes about 21 to 35 N m, so cuts are limited at large diameters
(decided 2026-12-04).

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

## Thread-trim slide

Still needed. With the blank gripped and the train engaged, the carriage cannot be shifted by a
fraction of a pitch.

## Cross slide and shaped turning

Stepper on the cross screw, 0.005 mm radial per step. With the stepper on the lead screw the
controller can step both together, which turns the 60 degree centre points (about 52 s a pass,
steps within 0.01, then lapped). This settles the missing taper slide.

## Thread-trim slide

Still needed. With the blank gripped and the train engaged, the carriage cannot be shifted by a
fraction of a pitch, and a clutch that could would be able to slip during a cut.

## Drill grip (open item from the fixes)

A 26 drill needs about 17 N m; two M8 screws on its 16 shank hold about 24. Too little margin.
Proposed: a flat on the shank under one screw.

## New part types, rough guess

Motor mount, countershaft and bearings, two pulleys, gearbox plates, shafts, gears, clutch dogs,
lead screw selector, stepper reductions: about 20 to 30, on top of the 61 designed.
Electromagnetic clutches and steppers are counted in the shared axis module and motor designs.
The shared module is not designed, so its stepping rate and clutch torque are assumptions.
