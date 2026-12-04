# Headstock, chuck, bed and carriage together. zc = saddle centre, c = cross position.
import importlib, math, itertools
import cadquery as cq
import assembly
m = lambda n: importlib.import_module("parts."+n)
O, X, Y, Z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)

def items(zc=-330, c=0, nut_open=False, r_pin=50):
    out, _ = assembly.items(r_pin)
    bar = m("way_bar").part
    front = bar.translate((40, -180, -700))
    out["bar_front"], out["bar_rear"] = front, front.mirror("YZ")
    for n, z in (("front", -712), ("rear", 270)):
        e = m("bed_end_plate")
        out["end_"+n] = e.make(e.variants[n]).translate((0, 0, z))
    out["spacer"] = m("bed_spacer").part.translate((0, 0, -315))
    for n, z in (("head", -99.9), ("tail", -659.9)):
        out["bracket_"+n] = m("screw_bracket").part.translate((0, 0, z))
    # 20 mm envelope instead of the true thread: conservative and much faster
    out["lead_screw"] = (assembly.cq.Workplane().add(cq.Solid.makeCylinder(7.5, 40, cq.Vector(0, -140, -100)))
        .union(cq.Workplane().add(cq.Solid.makeCylinder(10, 520, cq.Vector(0, -140, -620))))
        .union(cq.Workplane().add(cq.Solid.makeCylinder(7.5, 60, cq.Vector(0, -140, -680)))))
    out["coupling"] = m("coupling").part.translate((0, -140, -80))
    out["drive_shaft"] = m("drive_shaft").part.translate((0, -140, -60))

    at = lambda p: p.translate((0, 0, zc))
    out["saddle"] = at(m("saddle").part)
    k = m("keeper")
    out["keeper_f"] = at(k.make(k.variants["gib_side"]))
    out["keeper_r"] = at(k.make(k.variants["plain"]).mirror("YZ"))
    out["way_gib"] = at(m("way_gib").part)
    def slide(p):                       # cross-slide frame to lathe frame
        return at(p.rotate(O, X, -90).translate((c-110, -76, 0)))
    out["cross_slide"] = slide(m("cross_slide").part)
    out["cross_gib"] = slide(m("cross_gib").part)
    out["cross_nut"] = at(m("cross_nut").part.translate((c, 0, 0)))
    out["cross_screw"] = at(m("cross_screw").part.translate((0, -63, 0)))
    out["xbr_p"] = at(m("cross_bracket").part)
    out["xbr_n"] = at(m("cross_bracket").part.mirror("YZ"))
    out["apron"] = at(m("apron").part)
    s = 3.5 if nut_open else 0
    h = m("half_nut").part
    out["half_p"] = at(h.translate((s, 0, 0)))
    out["half_n"] = at(h.mirror("YZ").translate((-s, 0, 0)))
    cam = m("half_nut_cam")
    # slot radius under the pins: 15 closed, 18.5 open
    out["nut_cam"] = at(cam.part.rotate(O, Z, -cam.sweep if nut_open else 0).translate((0, -140, 30)))
    return out

def overlaps(out, only=None):
    shapes = {k: v.val() for k, v in out.items()}
    boxes = {k: s.BoundingBox() for k, s in shapes.items()}
    for a, b in itertools.combinations(shapes, 2):
        if only and not (a in only or b in only):
            continue
        A, B = boxes[a], boxes[b]
        if (A.xmin > B.xmax or B.xmin > A.xmax or A.ymin > B.ymax or B.ymin > A.ymax
                or A.zmin > B.zmax or B.zmin > A.zmax):
            continue
        v = shapes[a].intersect(shapes[b]).Volume()
        if v > 0.5:
            yield a, b, round(v, 1)

# screw axes (point on the axis inside each of the two parts) must be open in both
def holes(zc=-330):
    h = []
    for z in (-655, -645):
        h += [("bar_front", (55, -140, z)), ("bracket_tail", (32, -140, z))]
    for z in (-95, -85):
        h += [("bar_front", (55, -140, z)), ("bracket_head", (32, -140, z))]
    for z in (-310, -290):
        h += [("bar_front", (55, -174, z)), ("spacer", (32, -174, z))]
    for z in (110, 200):
        h += [("bar_front", (60, -110, z)), ("base", (60, -90, z))]
    for y in (-160, -120):
        h += [("bar_front", (55, y, -690)), ("end_front", (55, y, -706))]
    for z in (zc-70, zc, zc+70):
        h += [("saddle", (83, -90, z)), ("keeper_f", (83, -105, z)),
              ("saddle", (-77, -90, z)), ("keeper_r", (-77, -105, z))]
    for x in (-18, 18):
        for z in (zc-22, zc+22):
            h += [("saddle", (x, -90, z)), ("apron", (x, -110, z))]
    for x in (-24, 24):
        h += [("cross_slide", (x, -50, zc)), ("cross_nut", (x, -58, zc))]
    for z in (zc-22, zc+22):
        h += [("saddle", (95, -88, z)), ("xbr_p", (105, -88, z))]
    return h

MOVING = {"saddle", "keeper_f", "keeper_r", "way_gib", "cross_slide", "cross_gib", "cross_nut",
          "cross_screw", "xbr_p", "xbr_n", "apron", "half_p", "half_n", "nut_cam"}

if __name__ == "__main__":
    base = items()
    print("invalid or multi-solid:",
          [k for k, v in base.items() if not v.val().isValid() or len(v.solids().vals()) != 1])
    blocked = [(n, p) for n, p in holes() if base[n].val().isInside(cq.Vector(*p))]
    print(f"screw holes checked: {len(holes())}, blocked: {blocked}")
    seen = {}
    for a, b, v in overlaps(base):
        seen[(a, b)] = v
        print("overlap", a, b, v)
    for zc in (-158, -330, -500):
        for c in (-60, 0, 60):
            for opened in (False, True):
                new = [(a, b, v) for a, b, v in overlaps(items(zc, c, opened), MOVING) if (a, b) not in seen]
                print(f"zc={zc} c={c} open={opened}: new overlaps {new}")
