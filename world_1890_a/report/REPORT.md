# World_1890-A lathe cell and transfer arm: what was done and what was found

2026-12-22. Written for Joshua from the design in `world_1890_a/` (README steps 1 to 123). Numbers marked *(est.)* are estimates or hand calculations, not tests; nothing here has been built or run on real hardware.

## 1. The purpose

The Project asks how much information a replicator needs in the 1890s. The earlier estimate (`least_s_fable.md`) put the whole job at about 2 x 10^6 bits, with a range of 5 x 10^5 to 10^7. That estimate rests on a few unit costs: about 1,000 bits for the geometry of a part, about 1,170 bits for its process plan, about 3,400 bits per part type with everything included, about 60 part types for a lathe and about 600 part types for the whole replicator.

`LATHE_PILOT_SPEC.md` sets out to test those unit costs by designing one machine in enough detail that the information can be counted instead of guessed. The machine is a fully automated lathe cell:

- It accepts a workpiece placed within +-5 mm, centres and grips it, re-chucks and supports it, and machines it by turning, facing, boring, drilling, screw cutting and parting.
- It checks its work by touch, releases the part and clears its own chips.
- Capacity: at least 18 cm swing and 45 cm between centres. Accuracy: about 0.02 mm on diameters and 0.05 mm over 300 mm on the lead screw (metric, 20 mm diameter, 4 mm pitch).
- World rules: semi-finished stock, no foundry, accuracy from procedure rather than from precise machines, electric power, touch and limit sensing, and nothing later than 1975 (diodes and magnetic logic allowed).
- A transfer arm on a rail car loads the chuck, moves the tailstock and steady rest, and carries parts between stations. The arm was added to the pilot because the lathe cannot be automated without it.

Information is counted as raw LZMA2 bits of the design files (`tools/measure.py`, `tools/corpus_bits.py`). That is an upper-side proxy for the true information content, and I treat it as such throughout.

![The cell](img/overview.jpg)

Figure 1. The cell as designed: lathe on the left, the arm on its rail car at the dock, the input and output stations either side of the track. (CadQuery model; the tool rack, tailstock and steady rest are parked elsewhere and not drawn.)

## 2. How the lathe works

![Labelled lathe](img/lathe_labelled.jpg)

Figure 2. The lathe with its main parts named. The headstock is on the right, the work end on the left.

**Bed and carriage.** Two steel bars on edge (30 x 80, 1,040 long) form the ways. The saddle travels 620 mm along them and carries the cross slide, a four-station turret on a vertical axis, and the modules that drive them. Nothing flexes: power reaches the saddle through conductor bars along the bed with sliding shoes, and the cross slide has its own conductor strips for the turret modules. The half nut is turned by a rod running along the bed.

![Carriage section](img/carriage_cut.jpg)

Figure 3. Section across the saddle and turret at z -330. The turret tower sits on the cross slide, which rides on the saddle, which rides on the bed bars; the lead screw and half nut run underneath.

**Headstock and spindle.** The spindle has a 26 mm bore and runs in two split bush bearings, with a pulley between them and preload nuts at the rear. A 750 W shared DC motor drives it through two belts and sliding-gear clusters (33 to 300 rpm). A separate thread gearbox, also sliding-gear clusters moved by small fork-and-screw modules, ties the lead screw to the spindle.

![Headstock section](img/head_cut.jpg)

Figure 4. Headstock cut along the spindle axis.

**The chuck.** This is the part the whole cell's automation hangs on. Three stepped soft jaws slide on pins in three spiral slots of a cam ring. A worm turns the ring, and the arm turns the worm from outside with a key (a torque-limited module on the arm), while a solenoid-driven detent plunger holds the spindle still. There is no drawtube, so the spindle bore stays clear. The worm self-locks, so the chuck keeps its grip with the power off.

![Chuck section along the axis](img/chuck_cut.jpg)

Figure 5. Chuck and spindle nose cut along the axis.

![Chuck section across the jaws](img/chuck_front.jpg)

Figure 6. Section across the jaws, seen from the work side: three jaws, the spiral-slotted cam ring and the worm that turns it.

Hand calculation of the grip *(est.)*: a key torque of 3 N.m (accepted as the design value on 2026-12-18) gives about 0.6 to 0.9 kN per jaw at large openings and up to 1.3 kN on small bar. That limits the cutting torque to roughly 12 to 15 N.m, so disc work is finishing cuts only. The animation exposed an error in the original grip analysis: the free outer step of the jaw is 12 mm high, not 26, which raises the contact pressure on a bar from about 170 to about 250 MPa *(est.)*, near yield for mild steel. The jaws are soft mild steel; for the disc spigot they are bored in place to size.

**Tools, threads and chips.** The turret holds a turning tool, a touch probe, a parting tool and a boring bar. It indexes by lifting off a four-groove Vee coupling, turning and dropping back, which locates it by geometry rather than by a precise pin. Because a lead screw is always longer than the lathe's distance between centres, screws are cut in several settings through the spindle: the carriage is advanced by a slow worm drive and the thread phase is picked up by touch before each setting, then the screw is lapped. For chips, wipers sit on the ways, a brush tool carried by the arm sweeps the bed into a chip bin, and the rest is hand work at power lockout. Safety guards were dropped by decision (lockout is the maintenance safety) and coolant leaks and wear are ignored by the world rules.

**Control.** There is no controller in the design, only what it must do. Each axis is one shared module (motor, slip clutch, pulse ring, 216:1 planetary train). The lathe needs about 33 outputs, 11 contact inputs and 7 pulse counters *(est.)*, set out in `INTERFACE.md` and `LATHE_ELECTRICAL.md`.

## 3. How the arm works

The arm is cylindrical: a **turntable** (worm-driven helical bronze rim with a spring-set band brake), a **lift column** on two rods and a lift screw, a **telescoping boom** and a **wrist roll**. Every axis is driven by the same 125 x 80 x 80 mm axis module. Power and signals cross the rotating joints through collector rings and conductor bars, not through cables.

![Labelled arm](img/arm_labelled.jpg)

Figure 7. The arm with the turntable at -90 degrees, boom extended 100 mm and lift 300 mm.

![Arm section](img/arm_cut.jpg)

Figure 8. The arm cut along the boom: the dock base and latch, the turntable and collector drum, the two column rods and the ram inside the boom tube.

**Rail car and dock.** The arm sits on a rail car. At each machine it docks on two cones and a flat, pulled down by a central stud (a few kN *(est.)*). The overturning moment with 50 kg at 0.9 m is about 0.55 kN.m *(est.)*, and the rule is that the boom is stowed and low while the car moves. Power and data run along the track by frequency split.

**Tools.** The wrist carries one tool at a time and changes it at stands through a coupling with contact pins. The set is the bar gripper, a spreader beam that picks up the tailstock and steady rest, a nut driver for the M10 clamp bolts (10 N.m), the chuck key turner and the chip brush.

**The gripper.** The first design carried the work in a long cradle, which could not be released once the chuck held the bar: the cradle was trapped under it. Joshua chose to grip the bar itself, like the pipe grip of a pair of pliers. The two jaws have 120-degree V pads that close on the d95 bar at its centre, with 34 serration grooves (0.6 mm deep) to raise the friction; the cradle stays on the station. With friction 0.4 *(assumed)* the grip needs about 0.5 kN per jaw for a safety factor of 2, or about 1 N.m at the screw *(est.)*.

![Gripper](img/gripper.jpg)

Figure 9. The gripper body, axis module and jaws on a d95 bar.

![Gripper section](img/gripper_cut.jpg)

Figure 10. Section across the bar at its centre: the two V pads closed on the bar, the screw above them and the gripper body.

**Loading sequence.** The animation (`cadquery/animate.py`, 733 frames, about 37 s) runs one complete part: the arm picks a d95 bar from the input station, swings to the chuck, inserts it along the axis, the chuck closes and the gripper opens; the lathe makes three turning passes; the arm returns, grips the finished d70 part, the chuck opens and the part is carried to the output station and set down.

![Sequence](img/sequence.jpg)

Figure 11. Eight frames from the animation.

## 4. What it costs in information

![By kind](img/bits_by_kind.jpg)

Figure 12. Information by kind of file (raw LZMA2 bits).

The design is **242 part types** (about 60 were assumed). The counts:

| Kind | Files | Bits |
| --- | --- | --- |
| Part geometry (CadQuery scripts) | 242 | 296,320 |
| Specifications | 256 | 96,768 |
| Process plans, terse | 259 | 98,928 |
| Process plans, checkable | 292 | 249,032 |
| Assembly scripts (placing parts) | 26 | 265,352 |
| Libraries | 3 | 15,200 |
| Wire schedule | 1 | 6,744 |
| Checking and viewing tools | 6 | 69,520 |
| Everything except the terse plans, as one stream | 826 | 945,728 |

![Per type](img/per_type.jpg)

Figure 13. Per part type: the earlier estimate against the measurement.

|  | Per part type (bits) | Total, 242 types |
| --- | --- | --- |
| Minimal: geometry, terse plans, assembly | 2,820 | 0.68 Mbit |
| With checkable plans | 3,440 | 0.83 Mbit |
| With the specifications as well | 3,840 | 0.93 Mbit |

The earlier estimate assumed about 3,400 bits per type. The measured figure is close, but the pieces differ: geometry is 1,224 bits per type against 1,000, plans are 380 (terse) or 1,030 (checkable) against 1,170, and **assembly, which the earlier estimate had no row for, is about 1,100 per type**. Compressing everything as one stream saves only about 5 % over compressing the files separately, so there is little shared structure to exploit.

**Control and tape *(est.)*.** The compiled plans are the tape: 292 plans, 5,679 operations and 19,830 numbers. Coded with Huffman only, as a small computer could decode it, the tape is about 332 kbit including its word dictionary (see below). An earlier figure of 266 kbit left out the word arguments, counts and type flags. Handling for the arm is about 1,000 bits per type *(guess)*. A diode ROM for the interpreter is about 100 kbit and the netlist about 10 kbit. For heritable information it hardly matters whether one computer or nine small ones run the shop: the ROM and netlist are the same (`SHOP_COMPUTER_NEEDS.md`). It matters for building: about 57,000 cores and 51,000 diodes for one computer against about 200,000 cores and 173,000 diodes for nine.

**Wires.** 83 wires were scheduled (43.6 m in the schedule, probably 25 to 30 m). A random sample of 8 was routed as 3D tubes. A routed wire needs about 4 times (range 1.6 to 9) the information of its schedule row. The other 75 wires are not routed (a decision), and no looms or trays are designed.

**With Huffman only *(est.)*.** LZMA2 needs about 8 KiB of RAM to decode, which is more than a small shop computer would have. The R6 design decodes canonical Huffman with about 6 working bytes and two small tables in ROM. So `tools/corpus_huffman.py` recomputes the cost using only Huffman, one table per kind of file, with the table cost counted and code lengths limited to 15. It tries three codings: byte (each byte its own code), token (whole identifiers, white-space runs and single characters, with the dictionary spelling counted) and, for the checkable plans, a structured tape (operation, word and delta-coded number fields). These figures use today's files, which have grown since the table above, so the LZMA2 column is recomputed rather than copied.

![Huffman only](img/huffman.jpg)

Figure 15. Per part type, Huffman only against LZMA2 on the same files.

| Tier | Byte Huffman | Best Huffman per kind | LZMA2 |
| --- | --- | --- | --- |
| Minimal | 1.74 Mbit (7,178 per type) | 1.29 Mbit (5,343) | 0.76 Mbit (3,135) |
| With checkable plans | 2.41 Mbit (9,972) | 1.47 Mbit (6,092) | 0.91 Mbit (3,776) |
| With the specifications as well | 2.62 Mbit (10,811) | 1.62 Mbit (6,677) | 1.01 Mbit (4,178) |

Byte Huffman costs about 2.3 to 2.6 times LZMA2 and token Huffman about 1.7 to 1.9 times. The structured plan tape is about 1.3 times LZMA2. The structured tape is 331,897 bits: operations 20,711, counts for variable-length operations 10,408, argument-type flags 4,542, word arguments with their dictionary spelling 98,940, and numbers 197,296.

Scaled by part-type count with the checkable-plans figure (6,092 bits per type), 600 types would be about 3.7 Mbit and 2,400 types about 14.6 Mbit, which is about 1.6 times what LZMA2 gives. Huffman is an achievable figure and LZMA2 stays the better measure of the information itself. No decoder was written or run on the small machine, so decode speed and ROM size are not measured.

![Scaling](img/scaling.jpg)

Figure 14. Scaling to a whole replicator. The measured lathe cell gives 1.0 to 1.3 Mbit with control; 600 part types give 2.4 to 3.1 Mbit; 2,400 would give 9 to 12 Mbit.

## 5. What was found

1. **The per-type cost estimate holds.** About 3,400 bits per type was assumed and 2,800 to 3,800 were measured. At the earlier estimate's 600 part types that gives 2.4 to 3.1 Mbit, inside its range and about 1.5 times its central 2 Mbit.
2. **The part-type count is the weak assumption.** The lathe cell needed 242 types, four times the 60 assumed, because nuts, forks, springs, contacts, brackets and wire terminals are all part types. If the rest of the replicator is similarly detailed, 600 types is too few and the total moves toward the top of the earlier range (about 9 to 12 Mbit at 2,400 types). I cannot say which is right from one machine.
3. **Small samples misled.** The first three parts measured 2,400 to 3,000 bits of geometry each, roughly twice the 242-type figure. The README said not to extrapolate; the later count confirms it.
4. **Assembly is a real cost.** It is the largest single kind after geometry, and it was missing from the estimate.
5. **Detail turns up errors that a sketch would hide.** Several corrections came from running a check that had been left out of an earlier run, not from new ideas: coil windings that did not fit their windows (steps 51, 60, 67); turret springs too weak to hold the turret (step 73); a module support that clashed because the check omitted two assemblies (step 84); a spindle motor that the gripper hit, found only when the drive parts were added to the animation (step 122); and the jaw step that was 12 mm instead of 26. These are part of the finding: a design at the level of part geometry is checkable, and the checks do find things.
6. **Accuracy from procedure works on paper.** Nothing in the arm needs better than about 1 mm absolute: cones and jaws tolerate several mm and the rest is found by touch search. The chuck bores its own jaws in place, and thread phase is found by touch. None of this is tested. The design notes already say the 0.02 mm target is unlikely on re-gripped work.
7. **Decisions that changed the design:** a shared DC axis module (replacing the first-pass stepper drive), sliding-gear shifting in place of seven clutches (clutch coils could not be held on in the available space), no flexing cables anywhere, the pipe-grip gripper in place of the cradle, and serrated pads in place of more clamp force.

## 6. What is not known or not done

- **Not built or tested.** Forces, friction (0.4 on the pads is assumed), the 3 N.m key torque, the 1 N.m screw torque and the 0.02 mm accuracy are all untested.
- **Open lathe items:** the stale `chuck_load.py`; no drawn jaw stop at the d70 part's gripping position; the contactor arc test; running in the worm-wheel teeth; four tool-coupling wires (hand work); stock hardware (bolts, bearings) not drawn; the bench not designed; runs from the conductor strips to the controller.
- **Checks have gaps.** The clash tests run on every third arm frame, and not on the frames with the saddle cutting. The wires, the car park position, the tailstock, steady and tool stands are not in the animation.
- **Information not counted:** the other machines, the power plant, the manufacture of the computer, stock hardware (about +5 to 10 % *(est.)*), and real-world variance.
- **Control is only sized,** not designed; handling bits per type are a guess.
- **Huffman figures are not tested on a small computer.** They come from a script that counts bits. No decoder was written, and the structured tape format is one choice among several.

## 7. Reproducing it

From `world_1890_a/`: `python3 tools/corpus_bits.py` (information by kind); `python3 tools/corpus_huffman.py --lzma` (Huffman-only cost); `cd cadquery && python view.py --gearbox --drive --power --stations` (view the cell); `python animate.py --video out.webm` (the animation); `python report_figs.py CACHE_DIR OUT_DIR` and `python report_charts.py OUT_DIR` (the figures in this report; the cache comes from `animate.py`).