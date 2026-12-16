# World 1890 A lathe: wire schedule and a routed sample (README step 86, 2026-12-16)

**Question (Joshua):** how much more information does a routed 3D wire need than a line in the wire schedule?

## What exists
- `wires.txt` (written by `tools/make_wires.py`): the schedule, **83 wires, 43.6 m** (as estimated in LATHE_ELECTRICAL.md 5d, 5e, 5f, 5j, 5k). One line per wire: id, gauge, from, to, length in mm. Tower 14, selector 16, bed modules 28 plus 7 frame earths, 4 home leads, 8 bar feeds, detent 6. The 40 head-end junction studs are numbered s00..s39.
- `parts/jn_rail.py`: the head-end junction rails (new; they were "not drawn"): fibre rail on the bench at z 283..293 between the head end plate and gearbox plate_a; rail a x -120..180 with 30 M4 studs, rail b x 245..345 with 10 (the first location I tried, z 293..313, ran into gearbox plate_a and was moved). In `lathe.items`; no overlaps.
- A seeded random sample (`random.Random(1890).sample`) of 8 of the 83 wires, routed as 3D tubes (d1.8 insulated) by an A* search on a 2.5 mm grid through the whole assembly (lathe, carriage conductor system, selector, gearbox, spindle drive, rails, bench): `cadquery/wire_route.py` (scene and tube check), `cadquery/wire_astar.py` (router), `cadquery/wire_report.py`, result `wire_routes.txt` (whole mm corner points, first and last are the terminal tips). Terminal tips were chosen by me (studs on the module case faces, the contact lug, the leaf).
- Clash check in OpenCascade of the rounded routes against the real solids: clean, apart from the end of each tube touching its stud (0.8 mm3, contact).

## The sample
| wire | schedule length | routed length | corners (incl. 2 tips) |
|---|---|---|---|
| tw_m7 (tower jumper) | 90 | 105 | 4 |
| sel_ld4 (selector contact to cross module) | 280 | 171 | 5 |
| bed_sh_a_arm+ | 400 | 353 | 7 |
| bed_sh_a_clutch | 400 | 390 | 6 |
| bed_sh_s_arm+ | 400 | 404 | 7 |
| bed_crank_pulse | 900 | 339 | 6 |
| bed_pk_clutch | 900 | 429 | 7 |
| home_sh_s | 525 | 82 | 5 |
| sum | 3895 | 2273 | |

**The schedule's lengths were poor:** the sample is 42 % shorter than the schedule estimated (ratios 0.16 to 1.17); the long bed runs were the worst (the 0.9 m rule of thumb). The 43.6 m total is probably nearer 25 to 30 m.

## Information multiplier (`tools/wire_bits.py`, LZMA2 raw bits as in `tools/measure.py`)
- Schedule rows of the 8 sampled wires: 1536 bits (192 per wire; the all-83 file compresses to 81 per wire, because ids and names repeat). Routes of the same 8: 2424 bits (303 per wire).
- Routes alone over the schedule rows of the same wires: **1.6x**; schedule plus routes over the schedule: **2.2x**; route bits per wire over the all-wire schedule's per-wire figure: **3.7x**.
- Numbers per wire: schedule 2.0 (the length and the gauge), routes 18.6 (corner coordinates): **9x**.
- Hand estimate of the information content: a schedule row is about 22 bits (two endpoint names out of about 100 terminals, a length to 10 mm, the gauge); a route adds the interior corners, on average 3.9 per wire, each three coordinates at 1 mm over 300 to 800 mm (about 9 bits each), so about 100 bits more: **about 5x**.

**Summary: a routed wire needs roughly 4 times (range 1.6 to 9) the information of its schedule row.** The range is the method: compressed text of small files gives the low end, counting numbers the high end.

## What this does not show
- Eight wires, five of them on one gearbox/junction run: the sample is random, not representative; the standard error is large.
- The router finds a path free of clashes, not a *supported* path: the bed wires run 300 mm through air at the bench level (y -209), and a real loom needs clips on structure about every 100 mm, trays or a duct along the bed rear. That adds information (clip positions, tray geometry) that is not in the multiplier.
- The module terminals (studs on the case faces) are my assumption (MODULE.md does not locate them); the terminal positions are extra information shared between wires, and not counted per wire.
- A human or an AI might spec routes by a few rules (follow the bed rear at y -209, then drop to the stud) at much less than 100 bits per wire; the figure above is the information in an explicit corner list.
