#!/usr/bin/env python3
"""Subtract an expanded plan's cuts from its stock and compare with the geometry script."""
import importlib, math, sys
from pathlib import Path
sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "cadquery"))
import cadquery as cq

V = cq.Vector
AXIS = {"x": V(1, 0, 0), "y": V(0, 1, 0), "z": V(0, 0, 1)}

def cyl(axis, p, d, l):
    return cq.Solid.makeCylinder(d/2, l, V(*p), AXIS[axis])

def box(x, y, z, dx, dy, dz):
    return cq.Solid.makeBox(dx, dy, dz, V(x, y, z))

def ring(z0, z1, d, outer=400):
    return cyl("z", (0, 0, z0), outer, z1-z0).cut(cyl("z", (0, 0, z0), d, z1-z0))

def chamfer(z, d, c, way):
    r = d/2
    if way in ("up", "down"):                       # outer edge
        s = -1 if way == "up" else 1
        pts = [(r-c, z), (r+1, z), (r+1, z+s*(c+1))]
    else:                                           # bore mouth: mouth at z=low, mouth.end at z=high
        s = 1 if way == "mouth" else -1
        pts = [(r-1, z), (r+c, z), (r-1, z+s*(c+1))]
    return (cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0), (0, 1))).val()

def removal(w):
    op, a = w[0], w[1:]
    n = lambda i: float(a[i])
    if op in ("TURN", "LAP"):  return ring(n(0), n(1), n(2))
    if op == "FACE":  return cyl("z", (0, 0, n(0)), 400, n(1)-n(0))
    if op == "BORE":  return cyl(a[0], (n(1), n(2), n(3)), n(4), n(5))
    if op == "BOX":   return box(*map(float, a[:6]))
    if op == "CHAM":  return chamfer(n(0), n(1), n(2), a[3])
    if op == "PRISM":
        x0, x1, yz = n(0), n(1), [float(v) for v in a[2:]]
        pts = [V(x0, y, z) for y, z in zip(yz[::2], yz[1::2])]
        face = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
        return cq.Solid.extrudeLinear(face, V(x1-x0, 0, 0))

def run(name):
    work = None
    for line in (root / "plans_x" / f"{name}.txt").read_text().splitlines():
        w = line.split("#")[0].split()
        if not w:
            continue
        if w[0] == "STOCK":
            if w[1] == "ROD":
                work = cyl(w[2], (0, 0, float(w[3])), float(w[4]), float(w[5]))
            else:
                work = box(*map(float, w[2:8]))
            continue
        tool = removal(w)
        if tool is not None:
            work = work.cut(tool)
    want = importlib.import_module("parts." + name).part.val()
    left, gone = work.cut(want).Volume(), want.cut(work).Volume()
    print(f"{name}: material left over {left:.1f} mm3, cut away wrongly {gone:.1f} mm3, "
          f"solids {len(work.Solids())}, part volume {want.Volume():.0f}")

for name in sys.argv[1:] or ["spindle", "coupling", "saddle"]:
    run(name)
