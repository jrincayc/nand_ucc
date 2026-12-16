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

**Finding (2026-12-13): rapid is the thread train.** With the motor running and the train at 1:1 / 4 mm the screw turns at spindle speed, so 462 mm takes about 25 to 35 s at the top of the spindle range; there is no separate rapid drive. Only two sources need selecting, the train and the stepper.

## Lead screw drive selection (drawn 2026-12-13, README step 47)

Output shaft O (`out_shaft`, lathe z -40..118) turns the lead screw through the coupling. A sliding **dog collar** K (`dog_collar`, keyed on O) connects it to one of two sources, or neither:

| K position (crank angle) | K z0 | Connects O to | Use |
|---|---|---|---|
| S (180 degrees) | 68 | drive sleeve S (`drive_sleeve`, worm wheel 22 teeth, free on O) | stepper: positioning, fine feed, shaped turning |
| neutral (90) | 78 | nothing (2 mm clear each side) | screw free; half-nut open |
| T (0) | 88 | dog hub H (`dog_hub`) pinned on the thread train shaft T (`drive_shaft` variant t, z 120..506) | thread train, rapid |

- **Dogs:** a 14 wide lug (two half lugs split by the bore) on S and on H; two 15 wide slots in K; 8 deep. The lugs engage twice a turn, so shift at standstill and jog the stepper (or the spindle for T) by a few degrees if the first push meets a lug end; the module's slip clutch lets the crank wait.
- **Fork:** `crank_fork` (ring 5.6 thick in the groove d34, opens toward +x) with a block holding a 5.4 slot; a crank (`crank`, `crank_pin` d5 at radius 10) on `crank_shaft` through the rear bar, driven by a second axis module (180 degrees of crank travel is 1.2 s). The pin in the slot also keeps the fork from turning about the shaft.
- **Stepper path:** the carriage axis module (1296 pulses per turn, 25 rpm) on the +x side of the bars turns a worm shaft (`stp_worm`, 3 start, module 1.5, lead 14.14, through both bars and the keyed sleeve coupling `tt_coupling`) that meshes with S (22 teeth): 7.33:1. Lead screw 3.4 rpm: 0.23 mm/s; **0.00042 mm per pulse** (0.01 mm is 24 pulses); torque at the screw 5.4 x 7.33 = 40 N.m before worm losses against about 1.1 N.m needed. The old "stepper reductions" and "pickup 4:1 reduction" are not needed: the module already gives 1296 pulses per turn.
- **Why the worm:** the way bars (x +-40..70, y -200..-120 in the final frame) run the whole free length and a module is 80 square, so a module cannot sit beside the shaft with a gear train across the bar. The worm shaft crosses both bars at y -187.2 in the final frame (27.2 below the drive axis at y -160) through d15.03 plain bearing holes (`way_bar`; the rear bar also has the crank hole). The worm module is at x +162.5 (face +100) and the crank module at x -162.5 (face -100); both free of the gearbox, belt and bed.
- **Pedestal:** `screw_bracket` variant ped (22 thick, bore 30.05) at z 44..66 carries the sleeve journal d30; M8 through the bars at bar z 820, 830.
- **Checks:** no overlaps of any new part at S, neutral and T with the lathe, gearbox and spindle drive, and none with the carriage at six positions and two turret stations. Plans of `out_shaft`, `dog_collar`, `drive_sleeve`, `dog_hub`, `stp_worm`, `crank_shaft`, `crank`, `crank_pin`, `drive_shaft` (full and t), `way_bar` (front and rear), `screw_bracket` ped match.
- **Not done:** the thread of the worm and the tooth phase (collar drawn at the root); end and position contacts of the crank module (S, neutral, T); the worm and crank set screws and keys; wiring; the half-nut must be open in neutral.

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

Stepper on the cross screw, 0.005 mm radial per step (now an axis module on the saddle's -x end through a coupling, README step 82: 0.0023 mm per pulse). With the stepper on the lead screw the
controller can step both together, which turns the 60 degree centre points (about 52 s a pass,
steps within 0.01, then lapped). This settles the missing taper slide.

## Thread pickup

The lead screw is shifted endways, up to 2 either way, by an M30x1 sleeve in the head bracket,
turned through gears 28:36. A bronze-tipped screw presses the sleeve sideways to take up thread
play. 0.005 of shift is 1.8 degrees of sleeve, 1.4 degrees at the pinion: the stepper needs a
reduction (about 4:1 or more, depending on its step). 2026-12-13: not needed, an axis module gives 1296 pulses per turn, so the pinion on the module shaft shifts about 0.001 mm per pulse.

**Pickup drive drawn 2026-12-14 (README step 52; Joshua chose the slow worm).** A module directly under the sleeve hits the bench (y -240) and the bars, so the 36 tooth pinion is replaced by a single start worm (`pk_worm`: pitch d54, module 1.5, lead angle 1.7 degrees, meshing the 28 tooth sleeve wheel at the same centre distance 48) on a shaft along x that passes 0.5 mm under the way bars, in two bearing blocks (`pk_block`) on the bars' outer faces (two M6 each). A 32 to 16 gear pair (`gear_fixed` pk_big, pk_small, module 1.5) at x 104 speeds the shaft up 2:1 from an axis module at y -172 on the +x side (face at x 124). Numbers (hand): worm shaft 50 rpm, sleeve 1.8 rpm, **33.6 s per mm of shift (67 s for 2 mm, 134 s for the full +-2 range)**, 18144 pulses per mm (0.000055 mm per pulse), torque on the sleeve about 19 N.m at 25 percent worm efficiency (ample), self-locking (lead angle under the friction angle) so no holding current. To clear the worm shaft the saddle keepers are trimmed at the front end (+90 to +62, third bolt gone). The wheel's straight teeth must be cut with a 1.7 degree helix (cutter tilted on the dividing head); the worm thread is by specification, not modelled.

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

## Worm threads, tooth phase, keys and set screws (2026-12-15, README step 71)

Hand check of the stepper path worm (`stp_worm`, `drive_sleeve`) and the pickup worm (`pk_worm`). Nothing was redrawn; the findings change what must be specified.

**Tooth phase: not a problem.** A worm and its wheel have no phase relation: any angular position of the wheel meshes with some turn of the worm. Only the axial position matters, and it is right: the stepper worm collar is centred on the wheel's mid-plane (collar z 27..45 and wheel z 30..42 in the lathe frame, both mid 36), and the worm's axis x range is centred on the wheel axis (collar x -15..15).

**Stepper worm (3 start, module 1.5):** pitch diameter 21.75 (od 24.75, root 18.0), lead 14.137, lead angle 11.7 degrees, right hand, matched to the 22 tooth wheel (pitch diameter 33).
- **Centre distance finding:** the pitch circles need 27.375 and the drawn axes are 27.2 apart (worm shaft at y -187.2, wheel axis at y -160): 0.175 mm too close. Specified remedy, without moving the bearing holes: cut the worm's thread 0.35 mm shallower on the outside (od 24.4, same root 18.0, pitch circle moves to d21.4, so the pitch lines touch at 27.2) and take the backlash (about 0.1 mm) off the thread thickness. Tip to root clearance is then 27.2 - (12.2 + 14.625) = 0.375 mm, the standard 0.25 module.
- **Wheel form:** `drive_sleeve` is drawn with straight (spur) teeth. A worm needs a throated or at least helical wheel to make line contact; specify the wheel as a helical gear, 11.7 degrees, left hand (the cutter is a hob with the worm's lead). Not drawn: the model keeps spur teeth as an envelope.
- **Strength finding.** The module's clutch rating (5.4 N.m) through 7.33:1 puts 40 N.m on the wheel (tooth force 2400 N at its pitch radius 16.5), where the Lewis stress is about 400 MPa: more than plain iron's yield. The load actually needed is about 1.1 N.m at the screw (67 N). **Decision for the controller (MODULE.md: clutch torque is set by coil current):** the stepper module is limited to 1.3 N.m at its shaft (9.8 N.m at the wheel, 590 N, 100 MPa) in both directions while the dog collar is at S; all other uses keep their own limits. A jam then slips the clutch before it breaks teeth.
- **Not self-locking:** tan(lead angle) is 0.21, above any lubricated friction (0.05 to 0.15), so a cutting thrust can turn the screw back through the worm into the module. The back-drive torque at the module from a 1 kN thrust on a 3 mm lead is about 0.07 N.m: the module holds that by position control; with the module unpowered the carriage drifts under load (the half-nut should be open then, as in neutral).

**Pickup worm (single start, module 1.5):** pitch d54, lead 4.71, lead angle 1.6 degrees (the earlier text says 1.7: corrected). It is self-locking and runs against a plain spur wheel only as an envelope: same helical-hob remark as above, helix 1.6 degrees.

**Keys (checked):** both worms carry a 4 x 4 key in the 2 mm keyseats of `stp_worm` (z 0..5, for `tt_coupling`) and `pk_worm` (z 204..210, for the 16 tooth gear). At the module's 5.4 N.m: shear 2T/(d.w.L) = 36 MPa (5 long) and 30 MPa (6 long); bearing 4T/(d.h.L) = 72 and 60 MPa. Safe for plain iron, but 5 and 6 mm are short keys: the keyseats stay as drawn, and the coupling and gear are also tightened by their own M5 set screws.

**Set screws (specified, not drawn):** M5 x 8 cup point on the set collar of `stp_worm` (z 145..155), at `tt_coupling`, and on the two `gear_collar` collars and the 16 tooth gear of `pk_worm`. Lead screw side: the `drive_sleeve` is free on its shaft and needs none; the `dog_hub` is already cross-pinned (d4); the dog collar is keyed (`out_shaft` flat).
