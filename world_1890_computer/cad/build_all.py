"""Builds the STEP and STL files: core, plate, RAM stack (9 plates), ROM stack (16 plates).  Run: python3 build_all.py [outdir]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "parts"))
import cadquery as cq
from dims import *
from core import core, case_cup, case_lid, tape_ring
from plate import plate, centres
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "out")
os.makedirs(out, exist_ok=True)
def save(name, wp):
    cq.exporters.export(wp, f"{out}/{name}.step"); cq.exporters.export(wp, f"{out}/{name}.stl", tolerance=0.02)
def stack(n, name):
    pl = plate().val(); c = core().val(); parts = []
    for k in range(n):
        z = k * STACK_PITCH
        parts.append(pl.moved(cq.Location(cq.Vector(0, 0, z))))
        for (x, y) in centres():
            parts.append(c.moved(cq.Location(cq.Vector(x, y, z + PLATE_T - CASE_H - 0.1))))
    return cq.Workplane("XY").add(cq.Compound.makeCompound(parts))
save("core", core())
save("plate", plate())
pl_with = cq.Workplane("XY").add(cq.Compound.makeCompound([plate().val()] + [core().val().moved(cq.Location(cq.Vector(x, y, PLATE_T - CASE_H - 0.1))) for x, y in centres()]))
save("plate_with_cores", pl_with)
for name, n in (("ram_stack", RAM_PLATES), ("rom_stack", ROM_PLATES)):
    s = stack(n, name); save(name, s)
    bb = s.val().BoundingBox()
    print(f"{name}: {n} plates, {n * N * N} cores, bbox {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm")
c = core().val(); bb = c.BoundingBox(); p = plate().val()
print(f"core: bbox {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}, tape ring r {TAPE_RI:.3f}-{TAPE_RO:.3f}, valid {c.isValid()}")
print(f"plate: {PLATE:.0f} mm square x {PLATE_T} mm, valid {p.isValid()}, volume {p.Volume():.0f} mm3")
