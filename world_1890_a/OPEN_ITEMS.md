# Open items: arm, rail car, lathe (2026-12-12)

Taken from the weak-point lists and README "open" notes; the lathe part was re-audited on 2026-12-12.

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

## Lathe (re-audited 2026-12-12: README steps 1 to 20, `lathe.py`, `verify_plan.py`, LATHE_ELECTRICAL.md)

Audit result: the assembly check is clean except the known preload nuts, the chuck worm teeth, and the parting holder 1 mm into a jaw at saddle -158 (limit that station to -159). Every checkable plan matches its geometry, except `tt_band` (no checkable plan) and the lead screw and tail screw (checked with shortened threads). Items listed here before as open but **already fixed** in README steps 8 to 12: bearing blocks line bored together, way bar ends drilled flat on a horizontal spindle, chuck worm socket now a milled slot with a tongue on the key, spindle bore reach (saddle travel 620), tool reach to the jaws (turret overhang).

Done this round:
- Main motor and its mount, and belt tension for both belts (DRIVES.md "Motor mount and belt tension").
- Lathe electrical list: loads, sensors, interlocks, wiring counts (LATHE_ELECTRICAL.md).
- Final count: 150 drawn part types in all (arm 66 of them, some shared with the lathe, four new for the motor mount). Bits: MEASUREMENTS.md.

Still open, drawing work:
1. **Half-nut actuator.** No carriage-mounted device fits (LATHE_ELECTRICAL.md section 5); three options, bed rod recommended. Needs your choice.
2. **Carriage wiring.** The saddle carries the cross slide module, turret drives and contacts, so it needs power and signals without a flexing cable (LATHE_ELECTRICAL.md section 4): conductor bars on the bed, or a multiplexer. Not designed.
3. **Turret drives:** index drive, clamp nut drive, pin lever, lever motion check, thread-trim slide.
4. **Clutches:** the seven toothed clutches are a 60 x 20 envelope; their coil, tooth form and stationary coil bracket are not designed; the lead screw drive selection (thread train dog clutch, stepper, rapid) has no drawn parts; the 0.01 mm stepper reductions and the pickup 4:1 reduction are not designed.
5. **Chuck:** detent coil, drive key axis mounting, jaw grip surfaces and the bore-in-place procedure.
6. **Cover:** way wipers and chip guard (cover only); belt guard.
7. **Cradle seated contacts** at the stations (S11).

Not in the lathe's own part count: the half-nut and the turret items above would add about 10 part types.
