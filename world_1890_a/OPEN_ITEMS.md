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
- Half-nut drive by a bed rod (`halfnut.py`: `hn_rod`, `hn_pinion`, `hn_coupling`, `hn_carrier`, cam gear-cut, holes in brackets, end plate, apron) and carriage conductor bars and shoes (`carriage_power.py`: `cb_back`, `cb_hanger`, strips, bars, shoes), both decided by Joshua on 2026-12-12.
- Final count: 150 drawn part types in all (arm 66 of them, some shared with the lathe, four new for the motor mount). Bits: MEASUREMENTS.md.

Still open, drawing work:
1. **Carriage selector.** Drawn 2026-12-12 (ratchet stepping switch, `selector.py`; LATHE_ELECTRICAL.md 5a). No extra bars: shaped turning already works because the carriage module is on the bed. Linkage drawn 2026-12-13 (step magnet, lever, pawl, detent; no release magnet, the switch steps on around to home). Springs and return stroke drawn and checked 2026-12-13 (step 45). Still open: the coil winding and the wiring from the banks.
2. **Half-nut drive details:** the key flat is drawn (step 54). Still open: pinion neck wall 2.9 mm at the bore, cam tooth roots 1.25 mm from the slots; module wiring.
3. **Turret drives:** drawn 2026-12-13 as a lift-and-turn Vee coupling (LATHE_ELECTRICAL.md 5b, README step 46; the pin lever and solenoid are gone). Cross-slide conductors for the two modules drawn 2026-12-13 (LATHE_ELECTRICAL.md 5d, README step 50); no limit contacts (clamp by stall, index by count). Still open: the thread-trim slide, station recovery after a power loss, wires on the tower, springs and screws not drawn, the tower's clearance to the arm (checked 2026-12-13 at the chuck with the gripper, stations 0 to 2: clear; NEW: the gripper jaw overlaps the chuck detent coil on the +x side in that rough pose, so the chuck loading approach must be defined, step 58).
4. **Clutches:** replaced by sliding-gear clusters moved by fork and screw modules (decided and DRAWN 2026-12-12: `cluster` a/b/s, `shift_fork` a/b/s, `shift_screw`, `shift_rod`, `shift_bracket`, posts, `shifters.py`; CLUTCH.md, `tools/shifter_check.py`). Home contacts drawn 2026-12-13 (LATHE_ELECTRICAL.md 5c, README step 48). Still open for the shifters: far-end contacts if wanted, terminal strips and wire routes, modules' own mounting to the bracket, fork plans (shift_fork a and b now have checkable plans, step 55; shift_fork s and crank_fork do not: the checker's boolean fails on them), the plate variant b plan (tooth-end chamfers and the unused gear_free pin holes were done 2026-12-13, README step 49). Background (the old clutches): sized (CLUTCH.md): a continuous coil would be 40 W in a 5 W case and a pulsed one does not fit the envelope either (38 A pulse): decision needed between a bigger clutch, fork and screw shifting by modules (recommended), or fewer ratios; the five part types are not drawn and the envelopes still stand in `gearbox.py` and `spindle_drive.py`; the lead screw drive selection was drawn 2026-12-13 (dog collar, drive sleeve, worm and crank modules; DRIVES.md, README step 47) with no clutches; the 0.01 mm stepper reduction is the 7.33:1 worm and the pickup needs no 4:1 reduction (module gives 1296 pulses per turn). Still open there: crank module wiring (home contact drawn), worm thread and tooth phase, keys and set screws, the pickup module is mounted (step 52, slow worm: 34 s per mm), crank_fork plan (no checkable plan, see above).
5. **Chuck:** detent coil drawn 2026-12-14 (README step 51; winding sheet open), drive key axis mounting, jaw grip surfaces and the bore-in-place procedure.
6. **Cover and swarf (Joshua, 2026-12-13):** safety guards are dropped (the cell is automated and lockout of power is the maintenance safety; the arm is the real hazard), so no belt guard. Swarf is back in scope, reversing the 2026-12-10 rule for swarf only (coolant leaks, wear and other contamination are still ignored): way wipers, cross slide wipers, lead screw wipers and the chip pan are DONE (README step 56, option 1); the arm brush tool (option 2) is drawn too (README step 57, ARM.md Chip brush tool): it sweeps the bar tops and the bench at the pan's low edge. The chip bin is drawn (step 58; emptying it is open). Still open: brushing the turret Vee coupling, the chuck, the cradle seats and cones, the saddle and cross slide top (the 250 long tool body cannot reach near the saddle), the lead screw between the wipers, the pan supports, and the brush head's M10 screws. Where swarf matters: the way bars and keepers, the lead screw and half nut, the cross slide dovetail, the turret Vee coupling, the chuck, the cradle seats and cones, and the pickup worm.
7. **Cradle seated contacts** drawn 2026-12-14 (README step 53): insulated cones, two sense wires per station. Open: the wires from the cone spigots (M4 lugs) to the controller, dock cradle contacts if the dock's own seats need them, chips on the seats.

Part types added this round: 4 (motor mount) + 4 (half-nut drive) + 2 (conductor) = 10. Turret drive part types added 2026-12-13: `turret_gnut`, `index_ring`, `turret_pinion` (clamp, index), `turret_bridge`, `turret_dowel`, `turret_spring`; removed `index_pin`, `pin_lever`, `pin_bush`.
