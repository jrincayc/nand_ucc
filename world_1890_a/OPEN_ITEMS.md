# Open items: arm, rail car, lathe (2026-12-12)

Taken from the weak-point lists and README "open" notes; the lathe part is not re-audited since the early steps, so entries may already be fixed.

## Arm and rail car (ARM.md sections 7 to 25)

Mechanical:
1. Brake release (wedge and electromagnet), worm hob proof, shrink fit of the rim (section 25).
2. Module mounting: four corner through-bolts defined (MODULE.md), brackets for the wrist roll, nut driver, key turner and car not drawn in detail; the module case itself (`axis_module.py`) has no bolt holes.
3. Rail car: trip contacts at the stops; hooks only at the dock; no rail levelling; wires from the shoe to the dock posts and the car module; cover over the track conductor.
4. Limit contacts and home positions for lift, boom, roll, turntable (none drawn).
5. Brush leads and wires from the coupling channel to the wrist pin; bar-to-circuit assignment.
6. Latch drive at 84 percent of the module's rated torque; wedge preload nominal only.
7. Dock support: bench loading by the car (3.5 kN) is not designed.

Needs the computer: touch search of studs, bolt heads, key slot, cones; fault recovery; torque-limit calibration of the nut driver, key turner, gripper, latch (INTERFACE.md).

## Lathe (README, DRIVES.md, MACHINES.md)

1. A full lathe assembly check (headstock, bed, turret, tailstock, steady, drive together).
2. Drive: belt and main motor mount (motor sized in MOTOR.md, not drawn); gearbox gear collars and axial location; clutch-to-gear drive; half-nut cam actuator; lead-screw thread-trim slide.
3. Chuck: detent solenoid; key-slot approach; thin cam-ring wall; jaw grip surfaces and the bore-in-place procedure.
4. Plans listed as open in the README: bearing bores in both blocks in one pass, way bar ends (the plan now uses a horizontal long-work support), chuck worm blind socket, spindle bore drilling reach (about 40 mm short).
5. Way wipers and chip guard (a cover only, by the 2026-12-10 rule).
6. Sensor and signal list of the lathe (INTERFACE.md covers the arm side).
7. Final part-type count and bits estimate for the whole cell (arm 66 types, motor family about 14, module about 12, lathe 101 listed).
