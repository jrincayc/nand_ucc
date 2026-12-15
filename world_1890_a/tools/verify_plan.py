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

def zop(op, a):                                     # operations about the current turning axis
    n = lambda i: float(a[i])
    if op in ("TURN", "LAP"):  return ring(n(0), n(1), n(2))
    if op == "FACE":  return cyl("z", (0, 0, n(0)), 400, n(1)-n(0))
    if op == "CHAM":  return chamfer(n(0), n(1), n(2), a[3])
    if op == "PROFILE":                             # closed section in (radius, z)
        v = [float(x) for x in a]
        return cq.Workplane("XZ").polyline(list(zip(v[::2], v[1::2]))).close().revolve(360, (0, 0), (0, 1)).val()
    if op == "CROWN":                               # r_end r_mid z0 z1
        r0, r1, z0, z1 = map(float, a[:4])
        return (cq.Workplane("XZ").moveTo(r0, z0).threePointArc((r1, (z0+z1)/2), (r0, z1))
                .lineTo(200, z1).lineTo(200, z0).close().revolve(360, (0, 0), (0, 1))).val()
    if op == "THREADCUT":                           # major pitch depth z0 length
        from lib.features import trap_thread
        core = trap_thread(n(0), n(1), n(2), n(4)).val().translate(V(0, 0, n(3)))
        return cyl("z", (0, 0, n(3)), 400, n(4)).cut(core)

def turn_to(solid, axis):                           # map the z axis onto x or y
    if axis == "x": return solid.rotate(V(0, 0, 0), V(0, 1, 0), 90)
    if axis == "y": return solid.rotate(V(0, 0, 0), V(1, 0, 0), -90)
    return solid

def poly(axis, t0, t1, uv):
    at = {"x": lambda u, v: V(t0, u, v), "y": lambda u, v: V(u, t0, v), "z": lambda u, v: V(u, v, t0)}[axis]
    pts = [at(u, v) for u, v in zip(uv[::2], uv[1::2])]
    face = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
    return cq.Solid.extrudeLinear(face, AXIS[axis].multiply(t1-t0))

def removal(w, frame=("z", (0, 0, 0))):
    op, a = w[0], w[1:]
    n = lambda i: float(a[i])
    if op == "AT":                                  # AT axis angles OP ...
        base = removal(w[3:], frame)
        return [base.rotate(V(0, 0, 0), AXIS[a[0]], float(g)) for g in a[1].split(",")]
    if op in ("TURN", "LAP", "FACE", "CHAM", "PROFILE", "CROWN", "THREADCUT"):
        return turn_to(zop(op, a), frame[0]).translate(V(*frame[1]))
    if op == "GEAR":                                # module teeth z0 width; one tooth on +x
        from lib.gear import spur
        g = spur(n(0), int(a[1]), n(3)).val().translate(V(0, 0, n(2)))
        return turn_to(cyl("z", (0, 0, n(2)), 400, n(3)).cut(g), frame[0]).translate(V(*frame[1]))
    if op == "HELGEAR":                             # module teeth z0 width beta; one tooth on +x at z0
        from lib.gear import helical
        g = helical(n(0), int(a[1]), n(3), n(4)).val().translate(V(0, 0, n(2)))
        return turn_to(cyl("z", (0, 0, n(2)), 400, n(3)).cut(g), frame[0]).translate(V(*frame[1]))
    if op == "KEEP":                                # KEEP z0 z1 u v ...: remove everything outside the polygon, z0..z1 (axis z)
        return box(-1000, -1000, n(0), 2000, 2000, n(1)-n(0)).cut(poly("z", n(0), n(1), [float(v) for v in a[2:]]))
    if op == "POLY":  return poly(a[0], n(1), n(2), [float(v) for v in a[3:]])
    if op == "BOREV": return cq.Solid.makeCylinder(n(6)/2, n(7), V(n(0), n(1), n(2)), V(n(3), n(4), n(5)))
    if op == "ARCSLOT":                             # cx cy radius width deg0 deg1 z0 depth
        cx, cy, R, wd, g0, g1, z0, dp = map(float, a[:8])
        pt = lambda r, g: V(cx+r*math.cos(math.radians(g)), cy+r*math.sin(math.radians(g)), z0)
        gm = (g0+g1)/2
        edges = [cq.Edge.makeThreePointArc(pt(R+wd/2, g0), pt(R+wd/2, gm), pt(R+wd/2, g1)),
                 cq.Edge.makeLine(pt(R+wd/2, g1), pt(R-wd/2, g1)),
                 cq.Edge.makeThreePointArc(pt(R-wd/2, g1), pt(R-wd/2, gm), pt(R-wd/2, g0)),
                 cq.Edge.makeLine(pt(R-wd/2, g0), pt(R+wd/2, g0))]
        s = cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.assembleEdges(edges)), V(0, 0, dp))
        for g in (g0, g1):
            s = s.fuse(cyl("z", (pt(R, g).x, pt(R, g).y, z0), wd, dp))
        return s
    if op == "SPIRALSLOT":                          # r0 r1 deg0 sweep width steps depth
        r0, r1, g0, sw, wd, k, dp = n(0), n(1), n(2), n(3), n(4), int(a[5]), n(6)
        pts = [((r0+(r1-r0)*i/k)*math.cos(math.radians(g0+sw*i/k)),
                (r0+(r1-r0)*i/k)*math.sin(math.radians(g0+sw*i/k))) for i in range(k+1)]
        out = [cyl("z", (x, y, 0), wd, dp) for x, y in pts]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            m = math.hypot(bx-ax, by-ay)
            ox, oy = -(by-ay)/m*wd/2, (bx-ax)/m*wd/2
            out.append(poly("z", 0, dp, [ax+ox, ay+oy, bx+ox, by+oy, bx-ox, by-oy, ax-ox, ay-oy]))
        return out
    if op == "BORE":  return cyl(a[0], (n(1), n(2), n(3)), n(4), n(5))
    if op == "BOX":   return box(*map(float, a[:6]))
    if op == "PRISM":
        x0, x1, yz = n(0), n(1), [float(v) for v in a[2:]]
        pts = [V(x0, y, z) for y, z in zip(yz[::2], yz[1::2])]
        face = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
        return cq.Solid.extrudeLinear(face, V(x1-x0, 0, 0))

def run(name):
    work, frame = None, ("z", (0, 0, 0))
    base, _, var = name.partition(":")              # "part:variant" uses plans_x/part_variant.txt
    for line in (root / "plans_x" / f"{name.replace(':', '_')}.txt").read_text().splitlines():
        w = line.split("#")[0].split()
        if not w:
            continue
        if w[0] == "STOCK":
            if w[1] == "ROD":
                work = cyl(w[2], (0, 0, float(w[3])), float(w[4]), float(w[5]))
            elif w[1] == "CYL":
                work = cyl(w[2], tuple(map(float, w[3:6])), float(w[6]), float(w[7]))
            elif w[1] == "TUBE":                    # axis z0 od id length
                z0, od, bore, l = map(float, w[3:7])
                work = cyl(w[2], (0, 0, z0), od, l).cut(cyl(w[2], (0, 0, z0), bore, l))
            else:
                work = box(*map(float, w[2:8]))
            continue
        if w[0] == "FRAME":
            frame = (w[1], tuple(map(float, w[2:5])))
            continue
        tool = removal(w, frame)
        if tool is not None:
            fz = 1e-4 if w[0] == "THREADCUT" else None
            work = work.cut(*tool, tol=fz) if isinstance(tool, list) else work.cut(tool, tol=fz)
    mod = importlib.import_module("parts." + base)
    want = (mod.make(*mod.variants[var]) if var else mod.part).val()
    left, gone = work.cut(want).Volume(), want.cut(work).Volume()
    ok = left < 1 and gone < 1 and len(work.Solids()) == 1
    note = ""
    if not ok and len(work.Solids()) == 1:              # OCC's exact boolean can fail on coincident faces (shift_fork s, crank_fork): retry with a fuzzy tolerance
        l2, g2 = work.cut(want, tol=0.01).Volume(), want.cut(work, tol=0.01).Volume()
        if l2 < 1 and g2 < 1:
            ok, left, gone, note = True, l2, g2, " (fuzzy boolean 0.01)"
    print(f"{name}: {'ok' if ok else 'MISMATCH'} left {left:.1f}, wrongly cut {gone:.1f}, solids {len(work.Solids())}{note}", flush=True)
    return ok

names = sys.argv[1:] or sorted(p.stem for p in (root / "cadquery/parts").glob("*.py"))
missing = [n for n in names if not (root / "plans_x" / f"{n.replace(':', '_')}.txt").exists()]
good = sum(run(n) for n in names if n not in missing)
print(f"{good} of {len(names)} match; no plan for: {missing}")
