# Headstock, chuck, bed and carriage together. zc = saddle centre, c = cross position.
import importlib, math, itertools
import cadquery as cq
import assembly
m = lambda n: importlib.import_module("parts."+n)
O, X, Y, Z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)

H = 20                          # centre height added when the turret was designed
TX, TZ = 66, 27                 # turret axis relative to slide centre
HOLDERS = ("turning_holder", "probe_holder", "parting_holder", "boring_holder")

def items(zc=-330, c=0, nut_open=False, r_pin=50, station=0, shift=0):
    out, _ = assembly.items(r_pin)
    head = set(out)
    bar = m("way_bar").part
    front = bar.translate((40, -180, -770))
    out["bar_front"], out["bar_rear"] = front, front.mirror("YZ")
    for n, z in (("front", -782), ("rear", 270)):
        e = m("bed_end_plate")
        out["end_"+n] = e.make(e.variants[n]).translate((0, 0, z))
    out["spacer"] = m("bed_spacer").part.translate((0, 0, -315))
    for n, z in (("head", -99.9), ("tail", -679.9)):
        b = m("screw_bracket")
        out["bracket_"+n] = b.make(*b.variants[n]).translate((0, 0, z))
    # 20 mm envelope instead of the true thread: conservative and much faster
    seg = lambda d, z0, l: cq.Workplane().add(cq.Solid.makeCylinder(d/2, l, cq.Vector(0, -140, z0+shift)))
    out["lead_screw"] = seg(15, -103, 60).union(seg(20, -623, 520)).union(seg(15, -683, 60))
    out["thrust_sleeve"] = m("thrust_sleeve").part.translate((0, -140, -103+shift))
    g = m("gear_fixed")                 # sleeve gear and the pinion that turns it
    from lib.gear import spur
    turn = -90+180+(360/36)*(0.5+((-90/(360/28)) % 1))
    out["sleeve_gear"] = g.make(*g.variants["sleeve"]).translate((0, -140, -77+shift))
    out["sleeve_pinion"] = g.make(*g.variants["sleeve_pinion"]).rotate(O, Z, turn).translate((0, -188, -77))
    out["coupling"] = m("coupling").part.translate((0, -140, -64.5+shift))
    out["drive_shaft"] = m("drive_shaft").part.translate((0, -140, -40))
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
    for k in set(out)-head:
        out[k] = out[k].translate((0, -H, 0))
    out.update(turret(zc, c, station))
    return out

def turret(zc, c, station=0):
    """station: which holder faces the work: 0 turning, 1 probe, 2 parting, 3 boring."""
    place = lambda p: p.translate((c+TX, -40-H, zc+TZ))
    spin = lambda p, a: p.rotate(O, Y, a)
    t = {"t_base": place(m("turret_base").part), "t_post": place(m("turret_post").part),
         "t_nut": place(m("turret_nut").part.translate((0, 64, 0))),
         "t_pin": place(m("index_pin").part.translate((30, 8, 0))),
         "t_lever": place(m("pin_lever").part),
         "t_body": place(spin(m("turret_body").part, -90*station))}
    for i, (name, a) in enumerate(zip(HOLDERS, (0, 90, 180, 270))):
        t[name] = place(spin(m(name).part, a-90*station))
        if i == 0:                      # referenced cutting bit, for reach and clearance
            t["bit"] = place(spin(cq.Workplane().box(10, 10, 55, centered=False)
                                  .translate((-56, 50, 8)), -90*station))
        t[f"bush{i}"] = place(spin(m("pin_bush").part.translate((30, 22, 0)), a))
    return t

def tailstock(tip=-480, ext=168.14):
    """tip: z of the tail centre point; ext: quill front ahead of the base face (145 to 205)."""
    zb = tip-ext-(3+8*3**0.5)
    at = lambda p: p.translate((0, 0, zb))
    t = {"ts_"+n: at(m("tail_"+n).part) for n in ("base", "body", "screw", "cap", "gib")}
    qf = zb+ext
    t["ts_quill"] = m("tail_quill").part.translate((0, 0, qf-160))
    t["ts_nut"] = m("tail_nut").part.translate((0, 0, qf-160))
    t["ts_centre"] = m("tail_centre").part.translate((0, 0, qf))
    t["ts_lock"] = m("tail_lock").part.translate((0, 0, zb+110))
    c = m("tail_clamp").part.translate((0, 0, zb-65))
    t["ts_clamp_f"], t["ts_clamp_r"] = c, c.mirror("YZ")
    t.update(arm_fittings(zb, ((79, -45), (-79, -45)), ((-62, -96, -12), (48, -96, -12)), 20))
    return t

def arm_fittings(z, bolts, studs, spigot):
    """clamp bolts (driven by the arm) and lift studs (latched by it), on a base at z."""
    up = lambda p, x, y, zz: p.rotate(O, X, -90).translate((x, y, zz))
    t = {f"bolt{i}": up(m("clamp_bolt").part, x, -96, z+zz) for i, (x, zz) in enumerate(bolts)}
    stud = m("pull_stud")
    for i, (x, y, zz) in enumerate(studs):
        t[f"stud{i}"] = up(stud.make(spigot), x, y, z+zz)
    return t

def steady(z, d=40):
    """z: headstock-side face of the steady base; d: work diameter."""
    at = lambda p: p.translate((0, 0, z))
    g = m("tail_gib")
    t = {"sr_base": at(m("steady_base").part), "sr_frame": at(m("steady_frame").part),
         "sr_gib": at(g.make(g.variants["steady"]))}
    cl = m("tail_clamp")
    c = cl.make(*cl.variants["steady"]).translate((0, 0, z-40))
    t["sr_clamp_f"], t["sr_clamp_r"] = c, c.mirror("YZ")
    t.update({"sr_"+k: v for k, v in arm_fittings(z, ((125, -20), (-125, -20)), ((-75, 125, -20), (75, 125, -20)), 35).items()})
    for i, a in enumerate((90, 210, 330)):
        spin = lambda p: at(p.rotate(O, Z, a))
        t[f"sr_pad{i}"] = spin(m("steady_pad").part.translate((d/2, 0, 0)))
        t[f"sr_cap{i}"] = spin(m("steady_cap").part)
    return t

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
        if v > 0.5 and not (v < 1700 and threaded(a, b)):
            yield a, b, round(v, 1)

HOSTS = ("ts_base", "sr_frame", "ts_clamp_f", "ts_clamp_r", "sr_clamp_f", "sr_clamp_r")
def threaded(a, b):
    """a clamp bolt or lift stud in its tapped hole: threads are modelled plain, so they overlap."""
    return any(("stud" in p or "bolt" in p) and q in HOSTS for p, q in ((a, b), (b, a)))

# screw axes (point on the axis inside each of the two parts) must be open in both
def holes(zc=-330):
    h = []
    for z in (-675, -665):
        h += [("bar_front", (55, -140, z)), ("bracket_tail", (32, -140, z))]
    for z in (-95, -85):
        h += [("bar_front", (55, -140, z)), ("bracket_head", (32, -140, z))]
    for z in (-310, -290):
        h += [("bar_front", (55, -174, z)), ("spacer", (32, -174, z))]
    for z in (110, 200):
        h += [("bar_front", (60, -110, z)), ("base", (60, -90, z))]
    for y in (-160, -120):
        h += [("bar_front", (55, y, -760)), ("end_front", (55, y, -776))]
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
    h = [(n, (x, y-H, z)) for n, (x, y, z) in h]
    for dx in (-35, 35):
        for dz in (-35, 35):
            h += [("cross_slide", (TX+dx, -45-H, zc+TZ+dz)), ("t_base", (TX+dx, -35-H, zc+TZ+dz))]
    return h

MOVING = {"saddle", "keeper_f", "keeper_r", "way_gib", "cross_slide", "cross_gib", "cross_nut",
          "cross_screw", "xbr_p", "xbr_n", "apron", "half_p", "half_n", "nut_cam",
          "t_base", "t_post", "t_nut", "t_pin", "t_lever", "t_body", "bit", "bush0", "bush1", "bush2", "bush3", *HOLDERS}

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
    for zc in (-158, -330, -620):
        for c in (-60, 0, 70):
            for opened in (False, True):
                new = [(a, b, v) for a, b, v in overlaps(items(zc, c, opened), MOVING) if (a, b) not in seen]
                print(f"zc={zc} c={c} open={opened}: new overlaps {new}")
    for st in (1, 2, 3):
        new = [o for o in overlaps(items(-158, 0, station=st), MOVING) if o[:2] not in seen]
        print(f"station {st} at zc=-158 c=0: new overlaps {new}")
    work = cq.Solid.makeCylinder(47.5, 370, cq.Vector(0, 0, -450))     # 95 mm stock between centres
    b = items(-158, 0)["bit"].val().BoundingBox()
    print(f"bit with saddle at its headstock limit: z to {b.zmax:.1f} (jaw faces -68), x from {b.xmin:.1f}")
    hit = [k for k in ("cross_slide", "saddle", "bar_front", "t_base") if items(-330, 70)[k].val().intersect(work).Volume() > 0.5]
    print("95 mm work hits (slide fully out):", hit)
    t = turret(-330, 0)
    r = max(math.hypot(p.X-TX, p.Z-(-330+TZ)) for k in ("t_body", *HOLDERS) for p in t[k].val().Vertices())
    print(f"indexing sweep radius of body and holders: {r:.1f}")

    def clash(zc, c, extra, station=0):
        out = items(zc, c, station=station); out.update(extra)
        return list(overlaps(out, set(extra)))
    screw = {"lead_screw", "thrust_sleeve", "sleeve_gear", "sleeve_pinion", "coupling", "drive_shaft"}
    for sh in (-2, 0, 2):
        print(f"screw shifted {sh}: overlaps", [o for o in overlaps(items(-158, 0, shift=sh), screw) if o[:2] not in seen])
    print("head centre point z:", round(m("head_centre").part.val().BoundingBox().zmin, 1))
    print("tailstock alone and on bed:", clash(-330, 0, tailstock()))
    # (name, tip, quill extension, saddle z, cross position); bit radius = c + 10
    for name, tip, ext, zc, c in (
            ("long work, tool at tail end, d40", -480, 168.14, -570, 10),
            ("long work, tool at tail end, d95", -480, 168.14, -570, 37.5),
            ("long work, saddle mid", -480, 168.14, -330, 10),
            ("lead screw d20, 40 from end, quill out", -268, 205, -318, 0),
            ("lead screw thread root, 40 from end", -268, 205, -318, -2.25),
            ("lead screw thread root, mid", -268, 205, -250, -2.25),
            ("d20, 16 from end, quill out", -268, 205, -342, 0)):
        print(name, clash(zc, c, tailstock(tip, ext)))
    # spindle bore: drill (16 shank, 26 body) in the boring holder, tailstock off, steady 40 from the end
    end = -368.0                                   # free end of the 95 blank, faced
    cylz = lambda d, z0, l, x=0: cq.Solid.makeCylinder(d/2, l, cq.Vector(x, 0, z0), cq.Vector(0, 0, 1))
    for what, zc in (("start", -620), ("full depth", -455)):
        front = zc+TZ+40
        tip = front+185
        drill = cylz(16, front-70, 85).fuse(cylz(26, front+15, 170))
        work = cylz(95, end, -41-end).cut(cylz(26, end, 165))
        out = items(zc, -13, station=3)
        sr = steady(-312, 95)
        out.update(sr)
        hit = [o for o in overlaps(out, MOVING | set(sr)) if o[0] in MOVING | set(sr) or o[1] in MOVING | set(sr)]
        on_work = [k for k in MOVING if out[k].val().intersect(work).Volume() > 0.5]
        drill_hit = [k for k, v in out.items() if k != "boring_holder" and v.val().intersect(drill).Volume() > 0.5]
        print(f"spindle drilling, {what}: tip {tip:.0f} (end {end:.0f}), overlaps {hit}, on work {on_work}, drill hits {drill_hit}")
    # the saddle must be wholly tailward of the steady: zc <= z of steady - 130
    for d, zs, zc, c in ((95, -300, -435, 37.5), (95, -300, -430, 37.5), (95, -300, -570, 37.5),
                         (46, -330, -465, 13), (46, -330, -570, 13), (20, -243, -378, 0)):
        print(f"steady d{d} at {zs}, saddle {zc}:", clash(zc, c, steady(zs, d)))
    bar = items()["bar_front"].val().BoundingBox()
    print("tailstock base tail face at long work:", round(tailstock()["ts_base"].val().BoundingBox().zmin, 1),
          "bed bar ends:", round(bar.zmin, 1))

