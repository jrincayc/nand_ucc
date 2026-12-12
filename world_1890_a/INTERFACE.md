# What the arm, rail car and lathe need from the controller (v1, 2026-12-12)

For the computer design. Everything here is read off the mechanical design (ARM.md, MODULE.md, MOTOR.md, DRIVES.md); numbers are the design values, not measurements. Nothing is a controller design.

## 1. Actuators: every axis is one axis module

One module = a 24 V shunt motor (1.4 A, 34 W), a slip clutch on the fast shaft (torque set by coil current), and a pulse ring read at the fast shaft. Output d15 shaft, 216:1, rated 5.4 N.m at 25 rpm, peak 10.4 N.m for 30 s.

- **Drive per module:** armature current on/off and direction (reversing), field supply (constant), clutch coil current (analog or a few steps: the torque limit), no encoder.
- **Feedback per module:** pulse count, 6 per fast-shaft turn, so 1296 pulses per output turn, 600 pulses/s at full speed; direction is known only from the drive command (the ring gives no sign).
- **Not available:** absolute position, end-of-travel, stall flag. Stall is seen as pulses stopping while the drive is on.

| Module | Moves | Step per pulse | Speed | Typical move | Torque (design) | Notes |
|---|---|---|---|---|---|---|
| Lift | carriage on Tr20x4 screw, 500 mm | 0.0031 mm | 1.7 mm/s | 300 s full stroke | 4.2 N.m (77 %) | screw self-locks |
| Boom | ram on Tr20x4, 320 mm, chain 1:1.75 | 0.0021 mm | 1.9 mm/s | 170 s | 0.23 N.m | |
| Wrist roll | +-180 degrees, ratio 3.9 | 0.071 degree | 40 degrees/s | 9 s per turn | 0.8 N.m | |
| Turntable | worm 22.5:1, continuous | 0.012 degree (0.2 mm at 930) | 6.7 degrees/s | 27 s per 180 | 2.1 to 7.8 N.m | not self-locking: spring-set band brake, released by an electromagnet (drive it before the motor) |
| Dock latch | latch screw Tr12x3, 25 mm | 0.0023 mm | 0.58 mm/s | 20 s | 4.5 N.m (84 %) | highest torque use |
| Tool latch | same, on the wrist | 0.0023 mm | 0.58 mm/s | 20 s | 4.5 N.m | |
| Rail car | 1.5 m of rail, gear 2:1 | 0.11 mm | 59 mm/s | 25 s per 1.5 m | 2.4 N.m (44 %) | wheel slip: see section 3 |
| Tool: gripper (bar, disc), spreaders (2) | Tr20x4 two-hand screw, 33 mm each side | 0.0031 mm | 1.7 mm/s | 20 s | 1.0 N.m | clutch current = closing force |
| Tool: nut driver | 12 square spindle | 0.278 degree | | 50 s | 4.2 N.m at the module (10 N.m at the bolt) | torque limit by clutch |
| Tool: key turner | chuck key | 0.278 degree | | 5 s | 3 N.m (guess) | |

The latch, gripper and tool rows follow the same step formula (pitch / 1296 for screws; 360 / 1296 degrees for rotary tools); the exact figures are not recomputed here.

Other actuators: main drive motor 750 W, 110 V (MOTOR.md; speed by a Ward-Leonard converter, G21); electromagnetic clutches of the thread gearbox; turret index pin; chuck detent solenoid (DRIVES.md). Counts and currents of those are in DRIVES.md and are not repeated.

## 2. Sensing that exists, and what has to be invented

| Signal | State | Where |
|---|---|---|
| Pulse count of each module | designed | MODULE.md |
| Armature current, clutch current | at the supply | stall and load sensing |
| Touch probe (lathe turret) | in the world rules; holder drawn | lathe |
| Tool identity (circuit S) | architecture only | tool coupling contacts |
| Dock seated (circuit S or a trip contact) | not designed | dock plate |
| End-of-travel for lift, boom, car, turntable home | **none drawn**; each axis needs a stock trip contact (spring lever and contact), car stops are drawn (`car_stop`) but not the switch | ARM.md weak points |
| Latch open/closed | none; can be inferred from pulse count and stall | latch screws |
| Chuck key slot found | inferred from the key torque dropping | key turner |
| Bolt head found | inferred from the spindle stopping and the spring giving (10 mm float) | nut driver |

## 3. Procedures the controller must run (all by touch)

Touch search for: tool cones at the stands and at the wrist, the studs on the tailstock and steady, the bolt heads (12 square), the chuck key slot, the dock cones and stud, the station cradles. Stud and bolt search have a lead-in of 1.5 to 11 mm; none is tested.

Sequences listed in ARM.md: dock and undock, take and leave a tool, pick and carry a cradle, load a chuck and centres, turn work end for end, move and clamp the tailstock and the steady, turn the chuck key, travel on the rails (boom retracted and low).

Position references: the car is homed on a stop (`car_stop`), then counts pulses (0.11 mm per pulse); wheel slip is not bounded, so the dock position is confirmed by seating on the dock hooks. The arm's lift, boom and roll are homed on stops or trip contacts that are not designed; with no switch they would be homed by driving to the stall.

## 4. Electrical

- Arm bus: 24 V, four circuits P1, P2, E (earth and shield), S (spare: tool identity or latch sensing), 5 A each (assumed, not calculated). The earth is the frame; a ring or bar is spare.
- Signals: carrier on P1 and P2 over sliding contacts (rings and brushes): receiver not designed (G1). Each contact carries noise.
- Per axis in motion the arm draws 1.4 A at 24 V plus clutch coil; two or three axes at once are possible; the total is not summed.
- Rail car: power and signal through the track conductor (four bars, shoe).

## 5. Things the computer design should settle (open)

1. Magnetic pulse counters at 600/s per axis, 12 axes (G1).
2. Where the limit and home contacts go and who owns them (mechanical design or controller).
3. The latch torque margin is 16 percent: if the controller needs a higher latch force the module peak (10.4 N.m) is the ceiling.
4. A fault policy: dropped work, missed seat, jammed cradle, stalled axis (G18).
5. Calibration of the clutch current against torque (nut driver, key turner, gripper, latch).
