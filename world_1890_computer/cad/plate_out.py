"""Output ONE plate of any part: STEP and STL of the plate with its cores (or bare), a slot list, the windings and loops of its cores, and a labelled SVG map.

  python3 plate_out.py PART PLATE [--bare] [--discs] [--outdir DIR]
  PART = cpu | memsel | memout | rom | ram       PLATE = plate number (0 ... see the part's summary)
  --bare    plate only, no cores        --discs   (rom) add the disc board and its 256 discs
Writes DIR/PART_plateNN.{step,stl,csv,svg} (default DIR = plates/).  For cpu, memsel, memout the CSV also lists every winding of every core on the plate
and the loops that start or end on the plate (with the plate and slot of the other end); for rom it lists the disc lines and the rope wires of that group."""
import sys, os, csv, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "parts"))
ap = argparse.ArgumentParser()
ap.add_argument("part", choices=["cpu", "memsel", "memout", "rom", "ram"]); ap.add_argument("plate", type=int)
ap.add_argument("--bare", action="store_true"); ap.add_argument("--discs", action="store_true"); ap.add_argument("--outdir", default=os.path.join(HERE, "plates"))
a = ap.parse_args()
d = os.path.join(HERE, "mem" if a.part in ("rom", "ram") else "cpu", "out")
rows = list(csv.DictReader(open(f"{d}/{a.part}_cores.csv")))
nplates = max(int(r["plate"]) for r in rows) + 1
if not 0 <= a.plate < nplates: sys.exit(f"{a.part} has plates 0 to {nplates - 1}")
mine = [r for r in rows if int(r["plate"]) == a.plate]
os.makedirs(a.outdir, exist_ok=True)
base = f"{a.outdir}/{a.part}_plate{a.plate:02d}"
import cadquery as cq
from dims import *
from core import core
from plate import plate
o = -(N - 1) * PITCH / 2
parts = [plate().val()]
if not a.bare:
    c = core().val()
    for r in mine: parts.append(c.moved(cq.Location(cq.Vector(o + int(r["col"]) * PITCH, o + int(r["row"]) * PITCH, PLATE_T - CASE_H - 0.1))))
if a.discs and a.part == "rom" and a.plate < 16:
    parts.append(cq.Workplane("XY").workplane(offset=8).rect(PLATE, PLATE).extrude(2.0).val())
    for j in range(N * N): parts.append(cq.Workplane("XY").workplane(offset=10).center(o + (j % N) * PITCH, o + (j // N) * PITCH).circle(5.65).extrude(2.0).val())
s = cq.Workplane("XY").add(cq.Compound.makeCompound(parts))
cq.exporters.export(s, base + ".step"); cq.exporters.export(s, base + ".stl", tolerance=0.1, angularTolerance=0.5)
# slot list with windings and loops
extra_rows = []
if a.part in ("cpu", "memsel", "memout"):
    where = {r["name"]: (int(r["plate"]), int(r["row"]), int(r["col"])) for r in rows}
    wl = [w for w in csv.DictReader(open(f"{d}/{a.part}_windings.csv")) if w["name"] in {r["name"] for r in mine}]
    lp = []
    for l in csv.DictReader(open(f"{d}/{a.part}_loops.csv")):
        ends = [l["sender"]] + [t[:-3] if t.endswith("(-)") else t for t in l["receivers"].split()]
        if any(e in where and where[e][0] == a.plate for e in ends):
            lp.append((l["loop"], " ".join(f"{e}@{where[e][0]}.{where[e][1]}.{where[e][2]}" if e in where else e for e in ends), l["length_mm"]))
    extra_rows = [["WINDING", w["name"], w["winding"], w["ref"], w["turns"]] for w in wl] + [["LOOP", l[0], l[1], l[2], ""] for l in lp]
elif a.part == "rom" and a.plate < 16:
    for r in csv.DictReader(open(f"{d}/rom_discs.csv")):
        if int(r["plate"]) == a.plate: extra_rows.append(["DISC", r["name"], f"row {r['row']} col {r['col']}", r["row_line"] + " / " + r["col_line"], r["area"]])
    for r in csv.DictReader(open(f"{d}/rope_threading.csv")):
        if int(r["group"]) == a.plate: extra_rows.append(["WIRE", r["wire"], f"{r['cores_threaded']} cores", r["length_mm"], r["threaded_slots_in_path_order(row.col)"]])
elif a.part == "ram":
    for r in mine:
        x_, y_ = int(r["row"]), int(r["col"])
        if r["kind"] == "SEL":
            for t, ref, n in (("row", f"row line {x_}", 10), ("column", f"column line {y_}", 10), ("bias", "bias line (all 256 in series)", 5), ("output", f"word loop {x_ * 16 + y_}", 8)):
                extra_rows.append(["WINDING", r["name"], t, ref, n])
        elif r["kind"] == "MEM":
            b = int(r["plate"]) - 1
            for t, ref in (("word", f"word loop {x_ * 16 + y_}"), ("sense", f"sense line bit {b}"), ("info+", f"information line {2 * b}"), ("info-", f"information line {2 * b + 1}")):
                extra_rows.append(["WINDING", r["name"], t, ref, 1])
        else:
            extra_rows.append(["WINDING", r["name"], "sense chain stage", "SENSE.md", 8])
with open(base + ".csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["plate", a.plate, "part", a.part, "cores", len(mine), "bare" if a.bare else "with cores"])
    w.writerow(["slot"] + ["name", "kind", "level", "row", "col", "x_mm", "y_mm", "turns_total", "windings"])
    for r in mine: w.writerow(["SLOT", r["name"], r["kind"], r["level"], r["row"], r["col"], r["x_mm"], r["y_mm"], r["turns_total"], r["windings"]])
    for e in extra_rows: w.writerow(e)
colr = {"DLY": "#8fb6e0", "INH": "#e07a5f", "NOT": "#f2a65a", "OR": "#81b29a", "ONE": "#999", "RDR": "#c9a0dc", "TREE": "#a5d6a7", "INP": "#ffd166", "Q": "#7e57c2", "O": "#9575cd", "R": "#b39ddb",
        "LD": "#5e35b1", "RING": "#d4a373", "STB": "#e6c79c", "ROPE": "#8fb6e0", "S0": "#ffd166", "SEL": "#e07a5f", "MEM": "#81b29a", "SENSE": "#c9a0dc"}
cs = 40
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {16 * cs + 20} {16 * cs + 50}" font-family="sans-serif" font-size="7"><text x="10" y="14" font-size="11" font-weight="bold">{a.part} plate {a.plate}: {len(mine)} cores</text>']
for r in mine:
    x, y = 10 + int(r["col"]) * cs, 24 + int(r["row"]) * cs
    svg.append(f'<rect x="{x + 2}" y="{y + 2}" width="{cs - 4}" height="{cs - 4}" rx="4" fill="{colr.get(r["kind"], "#ccc")}" stroke="#333"/><text x="{x + 4}" y="{y + 16}">{r["name"]}</text><text x="{x + 4}" y="{y + 28}">L{r["level"]} {r["kind"]}</text>')
svg.append("</svg>"); open(base + ".svg", "w").write("\n".join(svg))
print(f"{base}.step .stl .csv .svg: {a.part} plate {a.plate} of {nplates}, {len(mine)} cores, {len(extra_rows)} winding/loop/disc rows" + (" (bare)" if a.bare else ""))
