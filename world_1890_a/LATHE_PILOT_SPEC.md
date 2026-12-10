# Lathe pilot: a detailed design of one World_1890-A subsystem (spec v0.14)

Status: started 2026-12-02. Decisions of 2026-11-27 and 2026-12-02 (section 10) applied.
Location: `world_1890_a/` in the nand_ucc repository.
Inputs (in nand_ucc): `speculation/least_s_fable.md` (the estimate under test), `speculation/opus_machine_estimation.md` (its parts census, row "Lathe ~60"), `replicators_report/REPLICATORS_REPORT.md` (how the project measured description size).

## 1. Purpose

`least_s_fable.md` estimates the heritable information of a World_1890-A replicator at about 2 x 10^6 bits, with a range of 5 x 10^5 to 10^7. The estimate scales from prices that no detailed design supports. This pilot designs one lathe in detail, measures those prices, and says whether the estimate's central value and range survive. It is the feasibility study and size estimate for the whole replicator; it proceeds in small reviewed steps, starting with sample parts.

| Quantity under test | Value in the estimate | Where it comes from |
|---|---|---|
| Part geometry | 1,000 bits per part type | The fable's adjustment of the report's 300 bits |
| Process plans | about 1,170 bits per part type (7 x 10^5 over 600 types) | Scaled with part complexity |
| All costs per part type | about 3,400 bits | Total over the 600-type census |
| Lathe part types | about 60 | Report census: bed, headstock, spindle, tailstock, carriage, cross slide, lead screw, half nut, change gears, chuck |

Compare like with like: geometry, process plans and assembly row by row. The 3,400 figure includes control code and the computer for the whole machine. Specifications, electrical design and adjustment procedures are reported as costs the estimate may have missed.

## 2. World rules

From World_1890-A, variant A:

- Semi-finished stock: bar and plate cut to length; drill rod and other catalogue ground stock; seamless tube.
- No foundry. Structures are machined from bar and plate, then bolted, riveted or brazed.
- Accuracy comes from procedure: three-plate scraping for flatness, the lathe's own lead screw for screws, ground stock as the reference.
- Power is electric from the shared dynamo/motor design. Automated axes use the shared axis module (lead-screw stage, electromagnetic clutch, ratchet stepper, limit switch, touch probe).
- Sensing is touch and limit switches.

Added 2026-11-27 (Joshua):

- **Plausibility rule.** Implausibly good luck or accuracy is allowed in variant A; physically impossible things are not. Anything that could happen with very low probability is allowed. Magic is not.
- **Technology rule.** A design may use technology newer than 1890 if it can be **built from 1890s stock and processes**. Hard limit: nothing later than 1975. Examples allowed if they can be made from 1890s materials:
  - solid-state diodes (for example point-contact or metal-oxide rectifiers);
  - parallel magnetic pulse-amplifier logic, as in *Digital Applications of Magnetic Devices* (Albert J. Meyerhoff, ed., 1960). This may be far more reliable than relays made from 1890s stock.

## 3. The requirement: a fully automated lathe cell

Everything is automated. Whatever delivers parts to the lathe will not position them accurately. So the lathe itself must:

1. **Accept** a workpiece placed in a receiving station within **±5 mm** (variant A), orientation known only roughly.
2. **Locate and grip** it without help: self-centring by the fixture itself (V-blocks, a funnel, end stops, a power-operated self-centring chuck or draw-in collet), confirmed by touch.
3. **Manipulate** it as the plan needs: re-chuck, reverse end for end, move between chuck and centres, support long work with tailstock or steady rest.
4. **Machine** it: turning, facing, boring, drilling on the axis, screw cutting, parting off. Tool changes by an indexed turret or tool post.
5. **Check** the result by touch against references.
6. **Release** it to an output station in a defined pose, and **clear chips** well enough to keep working.

The census lathe has none of this: no power chuck, turret, stations or sensing. Loading was left to the gantry manipulator (Manipulation group, 110 part types). The pilot therefore also tests whether "about 60 part types" survives full automation.

**Capacity:** at least **18 cm swing and 45 cm between centres**; larger is fine. (Raised from 40 cm: see section 8.)

**Workpiece envelope:** the lathe must be able to make all the turned parts the lathe itself needs. The envelope is derived from those parts, with round or hex stock, and special fixtures only where a part needs them. Turned parts of other machines that may not fit are listed, not designed for.

**Accuracy target (judgment):** about 0.02 mm on diameters; 0.05 mm over 300 mm on the lead screw.

**Threads:** metric. Lead screw 20 mm diameter, 4 mm pitch. Smallest change-gear set that covers the cell's own fasteners.

**Milling** is a separate machine and is out of scope. The census's dividing-head milling attachment is not part of this pilot. A shaper, drill press and dividing/milling capability are assumed to exist; the pilot outputs the list of other machines needed.

## 4. Boundary of the subsystem

The lathe cell is everything from "workpiece in the receiving station within ±5 mm" to "finished part presented at the output station".

- **Counted in the lathe:**
  - frame, spindle and drive, slides;
  - turret, chuck and its actuator, receiving and output stations, steady rest;
  - sensors, chip handling, local wiring and switchgear.
- **Counted once, elsewhere:** the shared axis module and the motor design. The pilot reports how many instances it uses and the bits to configure them, not their geometry.
- **Not designed:**
  - the controller hardware (expected to be something other than relays, for speed and life);
  - the transfer system: track, cars and transfer arm (section 10);
  - factory-wide scheduling.

**Loading (2026-12-04):** the shared transfer arm loads and unloads the chuck. This replaces the requirement that the lathe move work from its receiving station to the chuck itself. The arm is not counted in the lathe's parts; its use at the lathe is reported separately, with control and docking.

Local switchgear and interlocks use relays. The electrical design states the signal levels at the interface to the controller.

## 5. What gets produced

The aim is that everything in this section together is enough to build, assemble, adjust and run the complete lathe cell. A line marked *shared* is produced and drawn here but costed elsewhere, so it is reported separately from the lathe's own bits.

| Item | Form | Measured as |
|---|---|---|
| Part geometry | One parametric **CadQuery** script per part type, in a restricted house style (named parameters, shared library modules) | Bits per part type (see below), plus raw size and feature count |
| Part specification | For each part type, a fixed record: material, heat treatment, surface finish, critical dimensions and tolerances | Bits per part type |
| Standard hardware | Geometry of the bolts, nuts, rivets, pins, keys and springs the lathe uses, as one parametric library | Bits (shared with other subsystems; reported separately) |
| *Shared* components | Geometry of the axis module, motor, limit switch and touch probe, enough to place them in the assembly | Reported separately, not added to the lathe |
| Tooling of the cell | Turret tool holders, chuck jaws, steady-rest pads, receiving- and output-station fixtures. Cutting bits are referenced, not drawn | Counted with the lathe |
| Assembly | One script placing every part instance, with fits and the fastener schedule. Belts, cables and wiring are drawn as approximate routes | Bits |
| Electrical design | Schematic and wiring list: motors, clutches, steppers, sensors, chuck actuator, interlocks, and the connection to the controller | Bits |
| Process plans | One plan per part type, fixed structured text format: stock, set-ups, operations, tools, fixtures, checks. Includes the multi-setting plans of section 8 | Bits per plan |
| Assembly sequence | Ordered steps with tools and checks | Bits |
| Adjustment and alignment procedures | Scraping the bed and ways, adjusting gibs, setting bearing preload, aligning the tailstock, setting turret index stops, and lapping the lead screw. Each procedure has an acceptance check | Bits, listed separately; this tests the fable's "accuracy from procedure" |
| Control | **Rough size estimate only, no scripts.** List the cell's operating states, the operations per part and the variant A faults, then cost them per step, calibrated against the replicators' measured builder code | Bits, as a range, with the method shown |

Everything is plain text. **Counting method:** comments and blank lines are stripped, then compressed as raw LZMA2 (no container; `xz -9` adds roughly 50 bytes per file). Report each file alone, and all files of one kind compressed together divided by the count. The shared script library is reported once.

**Part type:** one script with several sizes counts once; mirrored parts count once; standard hardware is excluded.

**Completeness check.** The assembly script must render the whole cell from these files alone: every part, standard part, shared component and tooling item, with flexible items drawn as approximate routes. Every electrical item in the schematic must appear in the assembly, and every part in the assembly must have a geometry script, a specification and a process plan. Shared and standard items have their plans elsewhere.

## 6. Checks

Can be run:

- Every part script builds a single valid solid in CadQuery, with a volume check for swept shapes.
- The completeness check of section 5 passes.
- The assembly has no unintended interference, and the moving axes reach full travel without collision. This is checked at a few positions along each axis.
- Each process plan uses only stock, tools and fixtures that exist in this world, and every feature of the part is made by some operation.
- Every turned part the lathe must make for itself fits within its swing and between-centres capacity. Parts longer than the distance between centres, starting with the lead screw, must have a multi-setting plan (section 8).

Cannot be checked: whether tolerances can actually be held, cutting forces, chatter and wear, and whether a 1890s shop could make each part as planned. The report labels these as judgment.

## 7. Risk note

The design stays at the level of one machine cell. There is no factory-wide autonomous control, no full replicator integration, and no control scripts.

## 8. Making the lathe's own lead screw

The fable relies on "self-copying on the lathe for screws", with the lead screw as the lineage's master accuracy reference. A lead screw spans the carriage's travel plus its nut, and the headstock and tailstock add bed length beyond that. So **a lead screw is always longer than its own lathe's distance between centres**.

Two consequences:

- No lathe can cut its own lead screw in one setting between centres, however large it is made.
- A larger second lathe does not help. It would need a still larger third lathe for its own screw, so the regress never closes.

Closure needs a way to cut a thread longer than the distance between centres:

1. **Through-spindle, multi-setting cutting (adopted 2026-11-27).**
   - The screw blank passes through a hollow spindle, supported by a steady rest.
   - The lathe cuts one length of thread, advances the blank, grips it again, and picks up the thread's phase by touch before the next cut.
   - Added requirement: the spindle bore must exceed the lead-screw diameter, about 25–30 mm for a 20 mm screw.
   - Added procedure: thread-phase pickup by touch probe.
   - Errors: each re-grip adds a small phase error. Each length copies the same stretch of the parent's screw, so the parent's errors repeat with that period.
2. **Sectional lead screw (fallback).**
   - The screw is made in sections shorter than the distance between centres and joined with aligned couplings.
   - The sections are matched so the thread runs on across each joint.
   - This adds part types and a matching procedure.

Either can be followed by **lapping** with a long split nut, which averages local pitch errors, as in Maudslay's and Rowland's master screws. Lapping also limits error growth from generation to generation, which matters because each lead screw is a copy of the parent's.

Found in the first design pass (v0.5):

- Advancing the blank alone is not enough: the cut thread projects further from the chuck at each step. The sample plan reverses the blank once and cuts from both ends, with up to 35 cm projecting. This is why capacity rose to 45 cm between centres.
- Phase pickup needs a way to shift the tool along the thread. Done (2026-12-04) by shifting the lead screw endways with a threaded thrust sleeve in the head screw bracket, in place of the thread-trim slide first proposed.
- A through bore for the screw leaves little room for a chuck drawtube, so the chuck should be actuated from outside the bore.

The capacity stays at 18 cm swing. Option 1 adds a spindle-bore requirement, a steady rest, the thrust sleeve and one procedure.

## 9. Knock-on for the estimate itself

The technology rule changes an assumption in `least_s_fable.md`. Its "compute is scarce" check rests on relay contact life (about 10^8–10^9 useful operations per generation) and concludes that plans must be stored rather than searched for. If magnetic logic can be built from 1890s stock, that limit may rise by orders of magnitude. That would affect:

- the control row;
- the claim that time cannot be traded for stored bits.

The fable should note this. Revisiting it is outside the lathe pilot.

## 10. Decisions of 2026-12-02 and 12-03

Workpiece envelope, accuracy, part-type rule, threads, counting method, capacity of other machines and controller scope: as written in sections 3 to 5. First pass: draft part list, file formats and three sample parts (spindle, cross slide, lead screw), then review. Files are delivered to Joshua to commit.

2026-12-03: 45 cm between centres confirmed. Geometry is written in CadQuery (chosen by default; reversible). The OpenSCAD samples are frozen and out of date. Next step: headstock and chuck, with an assembly interference check.

Headstock and chuck choices: split bronze bushes in two bearing blocks on a base plate; three-jaw chuck with stepped soft jaws, a three-slot cam ring turned by a worm, driven from outside by a key while a detent holds the spindle. No drawtube, so the bore stays clear.

Bed and carriage (v0.7): two 30 x 80 ground flat bars on edge, 970 long, with the lead screw between them; saddle guided on the front bar, held down by keepers. The lead screw (620) covers carriage travel only; a plain drive shaft and coupling carry the drive past the headstock to the change gears. Cam-ring jaw pins moved out 2 mm.

Turret (v0.8): centre height raised 20 mm (swing now 24 cm over the bed, 12 cm over the cross slide). Four-station vertical-axis turret, off centre on the cross slide, indexed by a pin; turning, probe, parting and boring holders. Other machines list now includes power, computer and transfer between machines.

Tailstock and steady rest (v0.9; longer bed accepted 2026-12-03): way bars lengthened from 970 to 1040 to keep 45 cm between centres; overhanging tailstock barrel so the saddle passes under it; three-pad steady rest. Between-centres turning near the tail end is limited to about 24 mm diameter and over (superseded in v0.10).

Fixes (v0.10): turning holder inner face relieved 4 mm with a 55 mm bit, so d20 work and its thread clear the extended tail quill from 40 mm out; chuck worm and drive key use a slot and tongue; saddle travel to 620 (tail screw bracket moved 20 mm); the spindle bore is drilled 165 from each end with 16 mm shank drills projecting 185 from the boring holder, the tailstock lifted off; bearing blocks line bored together; screw brackets bored as parts. In section 8, the lead screw's free end is held by the tail centre, not a steady rest: a bed-mounted rest would hit the saddle during threading.

Drive train decisions (2026-12-04): fixed thread gearbox with ratios selected by toothed electromagnetic clutches, no change gears; cuts at large diameters are limited rather than enlarging the spindle drive; carbon tool steel cutting speeds; shared axis module stepping rate 50 steps/s. Lead screw driven by the gearbox, a stepper (0.01 mm per step) or a rapid drive from the motor. Spindle speed range 33 to 300 rpm (accepted 2026-12-04).

Transfer decisions (2026-12-04): rail cars on track made of ready-made panels; the transfer arm loads the chucks; loads limited to 50 kg. Track is extended either with flat cars whose data lines plug into one another (add a flat car, move the dumb car, add a panel, repeat) or by wiring every panel; either is acceptable, not yet chosen. Confirmed: cars without logic that dock at work positions; work carried in cradles that seat on cones. Open: arm reach and accuracy at the chuck; whether anything over 50 kg must be moved.

Thread pickup (2026-12-04): shift the lead screw with a thrust sleeve (no room for a slide under the turret without raising the centres). The coupling now slides on the drive shaft. Lead screw 640 (head journal 60).

Clamping (2026-12-09): the tailstock and steady rest are moved by the transfer arm (lift studs, no wiring on them) and clamped anywhere along the bars by arm-driven M10 bolts into clamp bars under the way bars (continuous clamping; agreed by Joshua). Friction hold about 1.5 kN per tailstock (assumed mu 0.15). Open: arm reach, finding the bolts, clamp sensing.
