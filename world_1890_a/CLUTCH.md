# Toothed clutch of the spindle drive and thread gearbox (sizing, 2026-12-12)

Seven instances (2 on the spindle jackshaft, 5 in the thread gearbox), each assumed to fit a 60 x 20 envelope and hold 35 N.m (DRIVES.md). `python tools/clutch_size.py` reproduces the numbers. **Sized, not drawn.**

## Finding: the clutch cannot be held on by its coil

A coil that pulls a dog ring across 2 mm at 0.6 T needs 955 ampere-turns. In the envelope's coil section (140 mm2, 45 % copper) at 24 V that is d0.37 wire, 576 turns, 1.66 A, **40 W**. The 60 x 20 case can shed about 5 W for a 60 K rise (10 W/m2K, hand figure), so a continuously energised clutch would run near 490 K above ambient. The old assumption "24 V, 1 A, coil on while engaged" (LATHE_ELECTRICAL.md, first version) is wrong.

## Design that fits

- **Pulsed shift, mechanical detent.** Two windings (engage, disengage) on a stationary body, 0.2 s pulse each; a spring ball detent holds the dog ring in either position with no current. Mean power one shift every 10 s is 0.8 W.
- **Parts (about 5 types, shared):** stationary coil body with two windings; dog ring pinned to the free gear (12 face dogs, 5 x 4 mm at r 21: 139 N each at 35 N.m, flank 6.9 MPa, root shear 4.6 MPa); sliding armature keyed to the shaft; detent ball and spring; a bracket from the gear plate (not drawn).
- **Shift at standstill.** Face dogs engage only at rest or nearly so: spindle stopped (and the lead screw drive stopped) for every ratio change. Add this as an interlock. A change of spindle speed or thread pitch mid-pass is then impossible; the spec's cuts do not need it.
- **Controller:** 2 pulse outputs per clutch, 14 in all (an H-bridge per clutch would cut that to 7 lines but needs polarity switching on the armature-style contacts).

## Not done

Drawing the five part types; replacing the 60 x 20 envelope in `gearbox.py` and `spindle_drive.py`; the lead screw drive selection clutches; coil winding and insulation plans; whether the detent holds against vibration and a 35 N.m reaction.

## Chuck detent (same reasoning)

The plunger (`detent_plunger`, tip 5.95 x 8 in the spindle notch) only has to hold while the arm's key turner works the chuck worm, which is seconds to a minute. Holding it **out** during cutting would be the continuous-coil mistake again, so: **spring-retracted, coil pushes it in** and holds only during key use.

- Load: key torque 3 N.m (a guess, ARM.md) at the notch radius of about 60 mm is 50 N on a 6 x 8 tip: about 1 MPa.
- Coil (hand estimate): 8 mm travel at 0.6 T needs about 3800 ampere-turns; in a 30 x 30 section at 24 V that is d0.73 wire, about 960 turns, 4 A, 95 W. (WRONG, corrected at the end of this file: that winding does not fit; the right one is 448 turns of d0.8 with a hold economiser.) A 60 s timeout is part of the interlock.
- Finding the notch: the controller turns the spindle slowly with the plunger pushed against the flange until it drops in (this is the "spindle angle" item in ARM.md section 25 weak points). The tip is hardened and has a 0.8 x 45 degree lead-in (step 60).
- Drawn 2026-12-14 (README step 51): the coil sits outboard of the chuck (x 86 and out), because only 21 mm lie between the chuck back plate and the front bearing block. Cup, coil (d70/d40 x 30), armature disc, return spring (envelope) and the lengthened plunger and bracket are in `assembly.py`; coil section 15 x 30 (450 mm2, about 0.6 fill for 960 turns of d0.73). Winding sheet: see the end of this file.

## Drawing attempt, 2026-12-12: the 60 x 20 envelope does not hold even the pulsed clutch

Laying out the parts (dog ring on the free gear, sliding keyed armature, two windings flanking the armature rim, 4 mm travel for 3 mm of dog engagement) shows the coils get about 25 to 30 mm2 each at OD 60. At 24 V that means about 50 turns and a **38 A pulse** (the arm's contacts carry 5 A). At a 5 A pulse each coil needs about 190 mm2 (OD 100, 3 mm travel) to 340 mm2 (OD 100, 4 mm). `tools/clutch_size.py` prints the table. So I did not draw the parts.

Options (decision needed):
1. **A bigger clutch**: about OD 100 x 45, two coils of 14 x 14. Its neighbours in the gearbox (centres are 50 to 100 apart) would have to move; the gear plates and shafts are redrawn.
2. **Fork and screw shifting**: a sliding dog on each shaft, moved by a fork on a screw with a small axis module for a whole stage (stage A has three gears: one module and a three-position fork; stage B one module; spindle drive one). Cuts 7 clutches to 3 modules (9 kg) but each shift takes about 10 s, and the modules need space beside the gearbox.
3. **Fewer ratios**: drop the spindle's 33 to 100 rpm range or thread ratios so fewer clutches are needed.

I recommend 2: modules are already designed, counted and shared, and a fork holds its position by the screw (self-locking), so there is no holding current and no detent.

## Option 2 chosen, 2026-12-12: sliding-gear clusters moved by fork and screw

Decision (Joshua): fork and screw shifting by axis modules replaces the seven toothed electromagnetic clutches.

**Layout (changed from the first idea of sliding dogs).** Sliding the driven gears as one keyed cluster is simpler than sliding dogs: no free-running gear, no pin holes, no clutch parts. The drivers stay fixed on the input shaft; the cluster on the output shaft has a *smaller pitch* than the drivers, so moving it by one step brings the next gear into line and takes the others out of mesh. The gears stay the same widths and ratios as now.

| Shifter | Drivers (fixed) | Cluster (slides) | Travel | Faces gap when out of mesh | Module |
|---|---|---|---|---|---|
| Thread stage A (S1 to S2) | z 314, 354, 394 | z 314, 340, 366, width 12 | 28 | 2 mm | 1 |
| Thread stage B (S2 to S3) | z 422, 462 | z 422, 448, width 12 | 14 | 2 mm | 1 |
| Spindle drive (countershaft to jackshaft) | z 220, 276 | z 220, 254, width 20 | 22 | 2 mm | 1 |

Output of `tools/shifter_check.py` (worst face gap 2 mm everywhere; clusters end at z 412, 480 and 302 including a 6 mm fork flange).  The cluster needs a long keyway on its shaft (shafts `middle` and jackshaft: keyways lengthened to travel + hub).

**Shifting.** A fork rides in a groove on the cluster hub; the fork nut runs on a Tr12 screw parallel to the shaft, driven by an axis module (rated 5.4 N.m, 216:1: shift force far above the 20 to 40 N needed). The screw is self-locking, so there is no holding current. The module's pulse ring counts the position (1296 pulses per turn, 3 mm lead: about 0.002 mm per pulse). The three positions are taught by running to the end stop and counting. Free space for the screws: the best clear spot near the thread gearbox is at about x -24, y -80 (32 mm clear radius), found by a scan of the plan view; the other two need checking after the gears are redrawn.

**Rules that follow.**
- Shift only with the spindle (or the thread train) stopped, then jog the input by half a tooth if the first push meets tooth-on-tooth: the module's slip clutch lets the fork wait, and the controller turns the drive a few degrees. Tooth ends are chamfered 45 degrees (about 1.5 mm).
- **Both pairs are in mesh during most of a shift (found 2027-01-01, README step 128).** The next pair meets after 2 mm, but the present pair only parts after a full face width: together for 10 of the 14 mm of a thread stage shift, and 18 of the 22 mm in the spindle drive. Two pairs of different ratio lock the two shafts, so the cluster only slides through where the teeth of both pairs line up. **Before a shift, with the present pair in mesh, turn the shafts to such an angle, then slide without turning.** The half tooth jog above is not enough by itself: once both pairs are in mesh the shafts cannot turn. `tools/shifter_check.py` prints how often the pairs line up; `cadquery/animate_lathe.py` (`shift_angle()`) finds the nearest angle and jogs to it. Open: how the controller knows the shaft angles, how much misfit the backlash and the 45 degree chamfers forgive, or a wider cluster travel with a true neutral between the pairs (OPEN_ITEMS.md).
- Time per shift about 10 s; three modules (9 kg) replace seven clutches.
- Loads in LATHE_ELECTRICAL.md change from seven coils to three armatures plus three limit/pulse inputs: not yet edited there.

**Not drawn yet** (the next step): `cluster_a`, `cluster_b`, `cluster_spindle` (keyed multi-gear hubs with groove), `shift_fork`, `shift_nut`, `shift_screw`, three module mounts, the changed shafts and plates; `gearbox.py` and `spindle_drive.py` still draw the old clutch envelopes.

## Drawn, 2026-12-12 (correction to the table above)

The first numbers (pitches 40/26, 40/26, 56/34) left a 0 mm gap between a cluster gear and the wrong driver; `tools/shifter_check.py` and a search over all driver/cluster pairs gave these pitches instead:

| Shifter | Drivers (fixed) | Cluster origin steps | Cluster pitch | Hub length | Fork groove centre |
|---|---|---|---|---|---|
| Stage A (S1 to S2) | z 314, 356, 398 (63, 54, 77 teeth) | 314, 328, 342 | 28 (63, 72, 49 teeth) | 84 | z origin + 76 |
| Stage B (S2 to S3) | z 430, 458 (48, 32 teeth) | 430, 444 | 14 (48, 64 teeth) | 42 | origin + 34 |
| Spindle (C to J) | z 220, 264 (d48, d24, module 2) | 220, 242 | 22 (d48, d72) | 58 | origin + 50 |

Parts: `cluster` (variants a, b, s; plans match), `shift_fork` (a, b, s; no checkable plan), `shift_screw` (ab, s), `shift_rod` (ab, s), `shift_bracket`, post tubes (`gearbox_spacer` variants post_ab 22, post_s 60), `shifters.py` (assembly). Screws: stage A at (-140, -160) on a plate widened to x -165; stage B at (0, -96); spindle at (250, -185) on plates widened to x 180 (jack posts moved to x 140). Each screw runs from a d8 tip in the far plate to a boss on the module's d15 shaft; a d10 guide rod stops the fork from turning. Module faces at z 536 (A, B) and z 410 (spindle, above the countershaft pulley). All 6 + 2 combined states checked: no overlaps; gearbox and `spindle_drive.py` run clean; stations and stands clean.

Done 2026-12-13: tooth ends chamfered 45 degrees by one module (`lib/gear.spur(ch=m)` in `gear_fixed`, `cluster`, `gear_free`); `gear_free` is now only the idler (pin holes removed, `TEETH` lists the cluster gears' tooth counts). Not done: the shaft keys are only keyseats (as before).

### Chuck detent coil winding sheet (2026-12-14, README step 60; corrects the 960 turns of d0.73 above)
The d0.73 / 960 turn figure cannot be wound: 960 turns of d0.73 is 402 mm2 of copper in a 450 mm2 section (fill 0.89; round wire cannot pass about 0.65). Redone for the same 3800 to 4200 ampere-turns:
- **Winding space:** bobbin tube d40 bore, 1 mm wall, flanges 1.5 thick: winding from d42 to d68 (13 mm radial) and 27 mm long, 351 mm2.
- **Winding:** 448 turns of d0.8 bare copper (d0.85 over heavy enamel): 14 layers of 32 turns, outer d about 65.4, one wrap of paper over the top; copper 0.34 kg, 75 m, 2.6 ohm cold, mean turn 168 mm; fill 0.6.
- **Pull-in:** 24 V gives 9.3 A, 4170 ampere-turns (about 170 N ideal at 8 mm, half that with leakage; the spring needs about 20 to 40 N), 223 W for about 2 s: 3.5 K rise.
- **Hold (economiser):** continuous 223 W would heat the coil by about 100 K in 60 s, so the coil holds with a series resistor of about 17 ohm that a normally closed contact short-circuits until the plunger is home and then opens (a contactor economiser, 1890s practice): 1.2 A, 540 ampere-turns, 4 W in the coil and 25 W in the resistor. With the 0.2 mm residual gap that is plenty to hold the spring. The contact and resistor sit on the stationary bracket (not drawn); the coil is fed by the controller's own relay, not the carriage bars (9 A is above the 5 A bar rating).
- Lead-in on the plunger tip: 0.8 x 45 degrees on both long edges (`detent_plunger`, plans verified).


## Detent economiser: brush contact and hold resistor (2026-12-15, README step 64)

Circuit: the coil's supply end takes +24 V from the controller; its other end N goes by one wire to the carbon brush and by another to the hold resistor R (17 ohm), whose far end is the chassis return. The plunger is steel and bolted through the bracket to the headstock, so it is at chassis potential. While the plunger is retracted (pulling in) the brush rests on the plunger body and shorts R: the coil takes the full 24 V (9.3 A, 4170 AT). When the plunger arrives home, the d9 x 7.2 relief on its body (x 66.4..73.6 at home) comes under the brush, which hangs 1.3 mm clear of the relief floor (it stops on the sleeve step) and the shunt opens: the coil current falls to 24 / (2.6 + 17) = 1.2 A and holds. The brush opens the shunt at 9.3 A (an arc at the carbon, which is the 1890 commutator brush case; the coil's own inductance pushes the current into R as the brush lifts, and the plunger covers its 8 mm in a few milliseconds (hand estimate), and the arc is short). Note: this depends on the chassis being the supply return for this circuit; LATHE_ELECTRICAL.md must show that wire (the seated-contact pad already uses a grounded return, step 53).

Parts: `det_sleeve` (fibre sleeve od 8 in a d8 radial bore of the bracket from the +y side face, y 4..46 at x 70, z 16), `det_brush` (carbon d6 tip, d7.2 collar, about 12 long), `det_bspring` (stock spring od 7, wire d0.8, 22.2 compressed, about 4 N), `det_bcap` (fibre plate 20 x 12 x 6 with a d7.3 boss, two M4 screws into side-face taps at x 62 and 78). The brush has a pigtail (not drawn) through the d1.6 hole in the cap to a terminal on the plate.

Hold resistor (`det_resistor`, not yet placed): 12 m of d0.3 iron wire (R about 1.41 ohm per metre, 17 ohm) wound at 1.0 pitch in 127 turns on a stoneware tube od 30 x id 16 x 130 with a grooved surface; 1.2 A at 17 ohm is 24.5 W, about 0.2 W per cm2 of wire surface in air. Resistivity of the iron is assumed 1.0e-7 ohm m; trim to 17 ohm on first winding by measuring.

## Detent economiser: blow-out contactor (2026-12-15, README step 83)
Supersedes the brush-as-contact above: the brush is now a mechanical trip pin (no current, no pigtail; the d1.6 pigtail hole is now d3.2 for the rod). A fibre rod lifts a 0.25 mm bronze leaf with a carbon button onto a fixed carbon button while the pin rides the plunger body; at the relief the spring drops the pin 1.5 mm and the leaf opens a 2.0 mm gap. A series coil (about 30 turns d1.2, 280 ampere-turns) on a plain-iron U yoke gives about 40 mT across the 9 mm pole gap and drives the arc into two fibre chute plates. Hand estimates, untested: contact force about 1 N, contact drop about 0.1 V, arc energy 1..3 J. The leaf and its 4 N spring balance is marginal (leaf force on the rod about 2.5 N at full travel); a stiffer brush spring is the first fix if it fails to open.

### Contactor redesign for margin (2026-12-18, README step 99)
Joshua asked for a redesign for margin. Changes (all hand estimates, untested): the leaf is 0.2 mm bronze (was 0.25), so its rate at the rod falls by about half (about 0.4 N/mm, force on the rod at full travel about 1.3 N against 2.5 N); the brush spring is stock d0.9 wire (was d0.8), 8 active turns, 3.6 N/mm, about 6.4 N on the brush while it rides the plunger body (was 4 N) and about 1.1 N at the relief, so the margin of spring over leaf at the body is about 5 N (was 1.5 N); the blow-out coil is 42 turns of d1.0 (7 per layer, 6 layers; was 30 turns d1.2): 390 ampere-turns at 9.3 A (was 280), about 55 mT over the 9 mm gap (was about 40), with a coil resistance of about 0.07 ohm (about 6 W for the 1 s rating). The same winding envelope. The carbon buttons are now their own part `ec_button` (leaf and post variants; 2.0 mm gap kept: leaf button top y 64.2, post button end y 66.2). Contact force falls to about 0.7 N (thinner leaf): the contact drop is still estimated at about 0.15 V. Arc energy 1 to 3 J is unchanged (the gap and the load are the same); only a test on the real contactor will show it.

