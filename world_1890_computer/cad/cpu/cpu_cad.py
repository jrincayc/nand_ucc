"""CPU plate stack and rack in CadQuery from out/placement.json (written by gen_cpu.py).
Plates and cores are the documented RAM/ROM parts (cad/parts), pockets only get a core where the placement uses the slot.
Not modelled: wires, diodes, windings (see out/cpu_windings.csv, out/cpu_loops.csv for those)."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "parts"))
import cadquery as cq
from dims import *
from core import core
from plate import plate
out = os.path.join(HERE, "out")
pl_json = json.load(open(f"{out}/cpu_placement.json"))
slots = {int(k): v for k, v in pl_json["slot"].items()}
nplates = pl_json["nplates"]
o = -(N - 1) * PITCH / 2
pl = plate().val(); c = core().val()
parts = []
for k in range(nplates):
    parts.append(pl.moved(cq.Location(cq.Vector(0, 0, k * STACK_PITCH))))
n = 0
for i, (p, r, col) in slots.items():
    x, y = o + col * PITCH, o + r * PITCH
    parts.append(c.moved(cq.Location(cq.Vector(x, y, p * STACK_PITCH + PLATE_T - CASE_H - 0.1))))
    n += 1
# rack: two end plates (no pockets) and four rods through the rod holes
d = PLATE / 2 - 6
top = (nplates - 1) * STACK_PITCH
for z in (-STACK_PITCH, top + STACK_PITCH):
    ep = cq.Workplane("XY").workplane(offset=z).rect(PLATE, PLATE).extrude(PLATE_T).faces(">Z").workplane().pushPoints([(d, d), (-d, d), (d, -d), (-d, -d)]).hole(5.0)
    parts.append(ep.val())
for (x, y) in [(d, d), (-d, d), (d, -d), (-d, -d)]:
    parts.append(cq.Workplane("XY").workplane(offset=-STACK_PITCH - 6).center(x, y).circle(2.4).extrude(top + 2 * STACK_PITCH + PLATE_T + 12).val())
s = cq.Workplane("XY").add(cq.Compound.makeCompound(parts))
cq.exporters.export(s, f"{out}/cpu_stack.step")
bb = s.val().BoundingBox()
print(f"cpu_stack: {nplates} plates, {n} cores, bbox {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm")
