"""Routes the sampled wires of wires.txt as 3D tubes (README step 86). Scene = lathe at zc -330, c 0, carriage conductor system, gearbox, spindle drive, junction rails.
usage: wire_route.py scene   (builds /tmp/scene.pkl, about 3 minutes)   |   wire_route.py route   (A* routes, writes ../wire_routes.txt)   |   wire_route.py check"""
import sys, pickle, heapq, math, importlib
import numpy as np
import cadquery as cq
sys.path.insert(0, ".")
import lathe, gearbox, spindle_drive, carriage_power as cp
ZC = -330
def build():
    sc = lathe.items(ZC, 0)
    sc.update(cp.fixed()); sc.update(cp.moving(ZC)); sc.update(gearbox.items()); sc.update(spindle_drive.items(0))
    jr = importlib.import_module("parts.jn_rail")
    sc["jn_rail_a"] = jr.make(*jr.variants["a"][:4]); sc["jn_rail_b"] = jr.make(*jr.variants["b"][:4])
    return sc
def mesh(sc):
    out = {}
    for k, v in sc.items():
        verts, tris = v.val().tessellate(0.6)
        out[k] = (np.array([(p.x, p.y, p.z) for p in verts]), np.array(tris))
    return out
def bbox(sc, k):
    b = sc[k].val().BoundingBox(); return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
if __name__ == "__main__":
    if sys.argv[1] == "scene":
        sc = build(); pickle.dump({"mesh": mesh(sc), "bb": {k: bbox(sc, k) for k in sc}}, open("/tmp/scene.pkl", "wb")); print(len(sc), "items")

OD = 1.8                                           # d1.0 copper with its insulation
def tube(pts, od=OD):
    t = None
    for a, b in zip(pts, pts[1:]):
        d = cq.Vector(*b)-cq.Vector(*a)
        s = cq.Workplane().add(cq.Solid.makeCylinder(od/2, d.Length, cq.Vector(*a), d))
        s = s.union(cq.Workplane().add(cq.Solid.makeSphere(od/2, cq.Vector(*a))))
        t = s if t is None else t.union(s)
    return t.union(cq.Workplane().add(cq.Solid.makeSphere(od/2, cq.Vector(*pts[-1]))))
if __name__ == "__main__" and sys.argv[1] == "check":
    routes = pickle.load(open("/tmp/routes.pkl", "rb"))
    sc = build()
    for w, g, a, b, r in routes:
        t = tube(r); tb = t.val().BoundingBox(); bad = []
        for k, v in sc.items():
            vb = v.val().BoundingBox()
            if vb.xmin > tb.xmax or vb.xmax < tb.xmin or vb.ymin > tb.ymax or vb.ymax < tb.ymin or vb.zmin > tb.zmax or vb.zmax < tb.zmin: continue
            vol = t.val().intersect(v.val()).Volume()
            if vol > 0.01: bad.append((k, round(vol, 2)))
        L = sum(math.dist(r[i], r[i+1]) for i in range(len(r)-1))
        print(w, "length", round(L), "clashes", bad, flush=True)
