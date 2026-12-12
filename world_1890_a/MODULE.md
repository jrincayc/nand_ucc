# Axis module (shared design), v2, 2026-12-11

Sized by hand formulas and a fit check in `cadquery/axis_module.py` (run it to reproduce every figure below); the motor inside is sized in `tools/motor_size.py` and described in `MOTOR.md`. The module is a shared component: counted once, reported separately from the lathe (spec: "counted once, elsewhere"). It is **sized, not drawn**: the inside is simple solids for the fit check only, with no part scripts or plans. Every instance in the arm, the car and the tools is still the 100 x 80 x 80 envelope of ARM.md sections 9 to 22.

**v2 corrections** (the motor was sized properly after v1): v1 assumed a d44 x 47 motor and 110 V. A wound field needs d73 x 69 (MOTOR.md), so the module is **125 x 80 x 80 and 3.0 kg**, not 100 x 80 x 80 and 1.9 kg; the supply is **24 V**; the motor runs at 6000 rpm with a 216:1 train.

## 1. What changed from the spec's description

The spec lists the module as "lead-screw stage, electromagnetic clutch, ratchet stepper, limit switch, touch probe". The sizing found that the **ratchet stepper cannot carry the arm axes**, so I redesigned the module (your standing permission to redesign):

- A solenoid pawl on a ratchet moves the load one tooth per pulse. At 50 steps per second, a 25 N pawl pulling 4 mm per tooth gives about 5 W of shaft power, and that already needs a large solenoid taking 50 to 100 W of pulses (efficiency 5 to 10 percent, my estimate). The arm needs 14 W at rated load. At 5 W the lift (4.2 N.m) turns at 11 rpm: 500 mm in 11 minutes, 2.2 times slower than the motor module (section 5).
- A small DC motor gives the same counting (and far more) from a pulse ring, at 34 W electrical for 14 W at the output shaft, 25 rpm.
- The slip clutch stays but moves to the fast shaft, where the torque is 200 times smaller, and becomes the torque limit (set by coil current).
- The limit switches and the touch probe are not in the module: end-of-travel switches belong to each axis (the arm has none yet) and the touch probe to the tool. The module counts and limits torque; it does not sense travel ends.

**Please confirm** that replacing the ratchet stepper by a motor with a pulse counter is acceptable. If not, the ratchet module is feasible only at about 5 W (table in section 5).

## 2. Layout (output end at x = 125)

Inside a steel case with 2.5 mm walls (125 x 80 x 80, 0.98 kg):

| x (mm) | Part | Size | Note |
|---|---|---|---|
| 3 to 72 | Motor | frame d73 x 69, armature d32 x 22 | 24 V shunt, 6000 rpm, 32.3 mN.m, 20.3 W shaft, 34 W input (1.41 A), 14 W losses, 1.27 kg (MOTOR.md) |
| 72.5 to 75.5 | Pulse ring and brush | d26 x 3, 6 segments | one pulse per segment: 600 per second at 6000 rpm |
| 75.5 to 84 | Slip clutch | d50 x 8 | electromagnetic friction, faces at mean radius 20, torque set by coil current; 5 N clamp holds 62 mN.m (the 10.4 N.m peak) |
| 84.5 to 115 | Three planetary stages | rings d58, d58, d70.5; face 5, 8, 8 | sun, planet, ring: (10, 20, 50) x 3 planets in each stage; module 1, 1, 1.25; ratios 6, 6, 6 = **216 : 1**; four carrier plates of 2.5 mm shared between stages |
| 115 to 125 | Spare, end wall boss and bush | | the output shaft d15 passes through the boss and sticks out 25 mm past x = 125; spare 4 mm |

Everything fits across the 80 x 80 section (largest part, the motor, is d73 in a 75 cavity).

## 3. Ratings (output shaft)

| Quantity | Value |
|---|---|
| Rated torque | 5.4 N.m (motor 32.3 mN.m, gear efficiency 0.78 with 0.92 per stage) |
| Speed at rated | about 25 rpm (no load 27.8 rpm) |
| Peak torque | 10.4 N.m for up to 30 s (motor at 1.9 times rated, 62 mN.m) |
| Pulse step | 1 / 1296 turn = 0.278 degrees of output |
| Supply | 24 V DC (MOTOR.md section 1), 1.4 A at rated, plus the clutch coil (about 0.1 A) |
| Mass | about 3.0 kg (the envelopes counted 5 kg each as steel) |

## 4. Checks

- **Gears.** At 10.4 N.m, Lewis bending with a dynamic factor of 1.3: stage 3 sun 60 MPa and planet 38 MPa (module 1.25; module 1 would give 94 MPa), stage 2 17 and 11 MPa, stage 1 5 and 3 MPa. At rated torque half of those. Mild steel, not hardened; the stage 3 sun at the peak is the highest.
- **Heat.** Losses at rated load 22 W; case surface 0.053 m2, 70 percent exposed, 10 W/m2K: case rise 58 K, windings about 83 K, inside the limit of cotton and silk insulation (about 90 K). The longest run (the lift, 300 s at 82 percent torque) heats the module by 3 K. Idle periods are long.
- **Fit.** Case, motor, pulse ring, clutch, three stages, plates and shaft as solids: all inside the cavity, no overlaps (`python axis_module.py`).
- **Torque limit on the clutch.** 62 mN.m at the fast shaft is the 10.4 N.m limit; the nut driver (3.3 N.m) and key turner (3 N.m) set it with coil current (the torque-limit weak points of the nut driver and key turner sections now have a device: the limit exists, but the current setting is not calibrated).

## 5. What each use needs (hand calculation from ARM.md)

| Use | Instances | Torque (N.m) | Percent of rated | Turns | Time at module speed |
|---|---|---|---|---|---|
| Lift screw | 1 | 4.2 | 77 | 125 | 300 s |
| Boom screw (1:1.5 chain) | 1 | 0.2 | 4 | 120 | 288 s |
| Wrist roll | 1 | 0.8 | 15 | 3.9 | 9 s |
| Dock latch screw | 1 | 4.7 | 86 | 8.3 | 20 s |
| Tool latch screw | 1 | 4.7 | 86 | 8.3 | 20 s |
| Turntable | 1 | 10.4 (2.8 light preload) | 191 (peak) | 6.25 | 16 s |
| Rail car | 1 | 2.4 | 44 | 10.6 | 25 s |
| Gripper and spreaders | 4 | 1.0 (friction guess) | 18 | 8.3 | 20 s |
| Nut driver | 1 | 3.3 | 61 | 21 | 50 s |
| Key turner | 1 | 3.0 (assumed) | 55 | 2 | 5 s |

Thirteen instances in the arm cell (the lathe's steppers use the same module and are counted in DRIVES.md, not here).

Resolution: one pulse is 0.0031 mm on the lift, 0.0021 mm on the boom screw, 0.071 degrees at the roll, 0.022 degrees at the turntable (0.36 mm at 930 mm), and 0.11 mm on the car.

**With the ratchet stepper** (alternative, 5 W): lift 11 minutes for 500 mm; turntable 180 degrees in 1.4 minutes at 10.4 N.m; latch screws about 50 s; car 32 s.

## 6. Parts (not drawn)

About 12 part types, counted once: case and cover, pulse ring, clutch coil body, clutch armature, ring gear (variants), sun, planet, carrier plate (variants), output shaft and bushes; plus the shared motor (about 15 part types, MOTOR.md) and the brush gear.

## 7. Weak points

1. **Every mount changes.** The module is 25 mm longer than the envelope in all 13 places, and its shaft position matches the envelope in only some (ARM.md section 24).
2. **The motor is a hand-sized design** with assumed air-gap flux, slot fill and current density (MOTOR.md section 7); the real length may differ by 10 mm either way.
3. **Pulse counting at 600 per second** is beyond the 50 steps per second assumed for relay counters (DRIVES.md); it needs the magnetic pulse counters of the controller (G1). Counting every 12th pulse (50 per second) gives 3.3 degrees of module turn, which is 0.27 degrees of table, 4.3 mm at 930 mm: too coarse for a 6.5 mm capture.
4. **Pulse ring contact life:** 600 closures per second is about 160,000 per full lift stroke (1296 per module turn, 125 turns); carbon and brass at this rate wear (wear ignored in World 1890 A).
5. **Slip clutch torque calibration:** the coil current to torque curve is not measured; torque goes roughly with the square of the current.
6. **Boom and car have torque to spare** (4 and 44 percent): a step-up in the mount would speed them 3 to 10 times; not done.
7. **24 V supply** and class O insulation are assumed (MOTOR.md); the contacts (5 A per circuit) carry 1.5 A.
8. **Backdriving:** a planetary train does not lock. The lift, boom and latch screws lock by themselves; the turntable and roll hold by friction, and the car relies on the engaged clutch and a shorted armature.

## Mounting interface (2026-12-12; defined here, not yet drawn in `axis_module.py`)

The thirteen mounts of ARM.md section 25 use the module as a plain 125 x 80 x 80 box with the output shaft on the centre of one 80 x 80 end face. How each is bolted is not drawn. The rule (to draw, G24): four M5 through-bolts along the 125 length at the case corners, on a 70 x 70 square (49.5 from the shaft axis), heads on the end plates; the motor frame (radius 36.5) and the stage 3 ring (about 35) leave the corners free. A bracket or plate takes the bolts at either end plate (the end plates are 2.5 thick, so the bolt heads need washers); the output shaft's pilot is the bracket's bore, not a spigot on the module. Mounts on a plate (turntable, latches, lift) bolt through the plate; the wrist roll, nut driver, key turner and car use their own brackets.
