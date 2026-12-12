# Technology-gap register (v0.7, 2026-12-12)

Things the World_1890-A replicator needs that were not standard in 1890. Part-type counts are rough GUESSES for ranking only. "Path" asks: is there a way to build it from 1890s stock and processes (rule of 2026-11-27, nothing later than 1975)?

Scales. Bits impact: how much it could add to the estimate (H = comparable to the whole lathe or more; M = a fraction of a lathe; L = small). Path risk: H = no known route from 1890s stock; M = route exists but unproven; L = routine.

| ID | Item | Group | 1890 status | Path | Guess: part types | Bits impact | Path risk | Counted so far |
|---|---|---|---|---|---|---|---|---|
| G1 | Controller (magnetic logic) | Control | none; 1950s | cores of tape-wound alloy or ferrite, fine insulated wire, winding machine, diodes | 100+ (cores, drivers, memory) | H | H | no (scope: rough control only) |
| G2 | Program storage and copying | Control | cards (1890) and tape exist | punched card or tape reader, duplicating punch; about 10^6 bits means 10^3+ cards | 10-20 | M | L | no |
| G3 | Transfer arm | Handling | none | cylindrical arm on a rail car (decided 2026-12-10) from shared axis modules; touch search; slip rings for power | 40-80 | H | M | partly (ARM.md v1.14: 66 part types of about 40-80) |
| G4 | Rail cars and panel track, power and data on rails | Handling | electric rail yes; data on rails no | frequency split (low pass power, high pass signal), docking cones | 20-40 | M | M | no |
| G5 | Track extension into new ground, site work | Handling | civil work yes; automated no | flat cars with plug-in data line, padstones | 10-20 | M | M | no |
| G6 | Wiring: cutting, stripping, termination, routing | Electrical | by hand | wire machines, soldering, harness fixtures | 30-60 (incl. connectors, terminals) | H | M | no (schematic only planned) |
| G7 | Varnish, shellac, mica, insulating tape (insulated wire itself is stock, Joshua 2026-12-10) | Materials | yes | stock or small process; treat as stock unless told otherwise | 0-5 | L | L | no |
| G8 | Heat treatment line with temperature control | Process | by eye and hand | furnace, thermocouple (1886), quench, arm handling | 15-30 | M | M | no |
| G9 | Automated scraping (flat, ways) | Process | hand skill | arm with marking and scraper, touch or optical-flat reading | 10-20 | M | H | no (procedures listed only) |
| G10 | Lapping of lead screws and ways | Process | hand | split lap nut, abrasive handling, in-process measurement | 5-10 | M | M | no |
| G11 | Closed-loop touch metrology | Metrology | dial indicators; touch probes in the world rules | probe plus reference artifacts; open-loop steppers recalibrated | 10-20 | M | M | partly (probe holder) |
| G12 | Reference artifacts: gauge blocks, optical flats, straightedges | Metrology | gauge blocks about 1896-1901 | lineage must make its own; lapping | 5-10 | M | M | no |
| G13 | Other machines automated: shaper, drill press, dividing and milling, tool grinder, saw, gear cutter | Machines | manual only | arm access, automated fixtures, tool change, chip clearing | 150-300 | H | M | no (listed only, MACHINES.md) |
| G14 | Tool grinding and tool handling (resharpen, replace, wear and breakage sensing) | Process | by hand | tool grinder plus arm plus probe | 15-30 | M | M | no |
| G15 | Springs, belts (join), seals, abrasives, brush carbon | Materials | exist | stock source or small machines | 10-20 | L | L | no |
| G16 | Magnetic alloys for clutch, solenoid and logic cores | Materials | iron yes; nickel-iron about 1914 | stock or process unclear | 5 | M | H | no |
| G17 | Rectifier material (copper oxide 1920s, selenium 1930s, point contact) | Materials | none | point-contact first | 5-10 | M | H | no |
| G18 | Fault detection and recovery (variant A faults) | Operation | operator | procedures; sensing | plan bits, 3-10 parts | M | M | no (control estimate only) |
| G19 | Maintenance: central lubrication, belt and bearing replacement, wipers | Operation | operator | pump, lines, arm tasks | 15-30 | M | L | partly (oil cup listed) |
| G20 | Chip, coolant and oil loop (collection, filtering, recycle) | Operation | by hand | augers, bins, filters | 10-15 | L | L | listed (5 types) |
| G21 | Power distribution and speed control | Electrical | Ward-Leonard (1891) | switchgear, local relays | 15-25 | M | L | no (loads not totalled) |
| G22 | Assembly by machine: thread starting, bolting, preload, gib setting, in-place line boring | Assembly | by hand | arm tasks, touch search, torque control | plan bits mostly | H | M | sequence listed only |
| G23 | Corrosion protection (blueing, oiling, plating) | Process | yes | bath and arm | 5 | L | L | no |
| G24 | Axis module and shared DC motor: 24 V wound-field motor (d73 x 69), slip clutch, pulse ring, 216:1 planetary train; 750 W main-drive motor from the same part types | Electrical | small DC motors yes (1890s fan motors); epicyclic trains yes | sheet-steel laminations (blanking die), wound field, needle winder for the armature, cut gears of module 1 to 1.25, brass and carbon pulse ring and commutator | about 12 module + 14 motor (counted once, not drawn; MODULE.md, MOTOR.md) | M | M | sized (2026-12-11) |
| G25 | Worm drive of the turntable: 4-start worm, helical bronze rim, unrelieved hob, spring-set band brake with electromagnet release | Mechanical | worm gearing and hobs (1890s) | hob on the lathe, milling attachment swivelled to 18.4 degrees, brake band (rolled strip) | 5 | M | M | drawn (ARM.md section 25); throat and brake release not proven |

## Ranking for sizing (first look)

1. G3 arm and G13 other machines: everything else waits on them. Arm first (ARM.md).
2. G1 controller with G2 storage: touches every machine. Needs a decision on how far to design it, since the pilot scope says rough control only.
3. G6 wiring (wire itself is stock, so the cost is cutting, stripping, termination and routing): likely the largest uncounted block after the above.
4. G22 assembly and G9 scraping: the procedures the fable says replace accuracy.
5. G8 heat treatment, G11/G12 metrology.

The rest are small or routine.

## Method notes

- Part-type numbers above are rough and will be replaced by designed counts as each item is sized.
- Each item sized gets: parts list, an interface to the lathe cell, a bits estimate, and a path-risk note.
- Weak spot of the register itself: it lists what I could think of; unknown unknowns are not counted. Add items on review.
