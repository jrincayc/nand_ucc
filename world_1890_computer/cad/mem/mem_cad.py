"""Memory-side solids: ROM rope stack with Cu2O disc boards, RAM stack, memsel and memout stacks, driver and clock boards, assembly envelope.
Reads out/*.csv (gen_mem.py) and ../cpu/out/{memsel,memout}_placement.json.  Not modelled: wires, windings, the S0 core size (a small core in a logic case here), power stage designs
(blocks are placeholders of the stated size).   Usage: python3 mem_cad.py [rom|ram|memsel|memout|boards|assembly|all]"""
import sys, os, csv, json
HERE = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(HERE, "out")
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "parts"))
import cadquery as cq
from dims import *
from core import core
from plate import plate
which = sys.argv[1] if len(sys.argv) > 1 else "all"
o = -(N - 1) * PITCH / 2
ROM_PITCH = 22.0
pl = plate().val(); cr = core().val()
def at(shape, x, y, z): return shape.moved(cq.Location(cq.Vector(x, y, z)))
def save(name, parts):
    s = cq.Workplane("XY").add(cq.Compound.makeCompound(parts)); cq.exporters.export(s, f"{out}/{name}.step")
    bb = s.val().BoundingBox(); print(f"{name}: bbox {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm")
def rack(parts, nz, pitch):
    d = PLATE / 2 - 6; top = (nz - 1) * pitch
    for z in (-pitch, top + pitch):
        parts.append(cq.Workplane("XY").workplane(offset=z).rect(PLATE, PLATE).extrude(PLATE_T).faces(">Z").workplane().pushPoints([(d, d), (-d, d), (d, -d), (-d, -d)]).hole(5.0).val())
    for (x, y) in [(d, d), (-d, d), (d, -d), (-d, -d)]:
        parts.append(cq.Workplane("XY").workplane(offset=-pitch - 6).center(x, y).circle(2.4).extrude(top + 2 * pitch + PLATE_T + 12).val())
def cores_csv(name): return list(csv.DictReader(open(f"{out}/{name}_cores.csv")))
def stack_from_csv(name, pitch, extra=None):
    rows = cores_csv(name); n = max(int(r["plate"]) for r in rows) + 1; parts = []
    for k in range(n): parts.append(at(pl, 0, 0, k * pitch))
    for r in rows: parts.append(at(cr, o + int(r["col"]) * PITCH, o + int(r["row"]) * PITCH, int(r["plate"]) * pitch + PLATE_T - CASE_H - 0.1))
    if extra: extra(parts, n)
    rack(parts, n, pitch); return parts
def discs(parts, n):                 # 1 cm2 Cu2O disc (11.3 mm), 2 mm thick, on a 2 mm board 8 mm above each rope plate (not the S0 plate)
    for k in range(n - 1):
        parts.append(cq.Workplane("XY").workplane(offset=k * ROM_PITCH + 8).rect(PLATE, PLATE).extrude(2.0).val())
        for j in range(N * N):
            parts.append(cq.Workplane("XY").workplane(offset=k * ROM_PITCH + 10).center(o + (j % N) * PITCH, o + (j // N) * PITCH).circle(5.65).extrude(2.0).val())
def sized(name, which_):
    j = json.load(open(os.path.join(HERE, "..", "cpu", "out", f"{name}_placement.json")))
    parts = []; n = j["nplates"]
    for k in range(n): parts.append(at(pl, 0, 0, k * STACK_PITCH))
    for i, (p, r, c) in j["slot"].items(): parts.append(at(cr, o + c * PITCH, o + r * PITCH, p * STACK_PITCH + PLATE_T - CASE_H - 0.1))
    rack(parts, n, STACK_PITCH); return parts
if which in ("rom", "all"): save("rom_rope_stack", stack_from_csv("rom", ROM_PITCH, discs))
if which in ("ram", "all"): save("ram_stack", stack_from_csv("ram", STACK_PITCH))
if which in ("memsel", "all"): save("memsel_stack", sized("memsel", None))
if which in ("memout", "all"): save("memout_stack", sized("memout", None))
if which in ("boards", "all"):
    # line-driver board 480 x 300: 240 power-stage blocks 24 x 14 x 12 mm in 16 rows x 15 columns; clock-driver board 600 x 700: 70 blocks 100 x 40 x 40
    parts = [cq.Workplane("XY").rect(480, 300).extrude(3).val()]
    for k in range(240):
        parts.append(cq.Workplane("XY").workplane(offset=3).center(-225 + (k % 15) * 31, -135 + (k // 15) * 17.5).rect(24, 14).extrude(12).val())
    save("line_driver_board", parts)
    parts = [cq.Workplane("XY").rect(600, 700).extrude(3).val()]
    for k in range(70):
        parts.append(cq.Workplane("XY").workplane(offset=3).center(-250 + (k % 5) * 115, -320 + (k // 5) * 48).rect(100, 40).extrude(40).val())
    save("clock_driver_board", parts)
if which in ("assembly", "all"):
    rows = list(csv.DictReader(open(f"{out}/assembly.csv"))); parts = []
    for r in rows:
        dx, dy, dz = float(r["dx_mm"]), float(r["dy_mm"]), float(r["dz_mm"])
        parts.append(cq.Workplane("XY").box(dx, dy, dz, centered=(False, False, False)).translate((float(r["x_mm"]), float(r["y_mm"]), 0)).val())
    save("assembly_envelope", parts)
