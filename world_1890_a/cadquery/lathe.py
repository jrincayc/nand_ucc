# Headstock, chuck, bed and carriage together. zc = saddle centre, c = cross position.
import importlib, math, itertools
import cadquery as cq
import assembly
from modenv import mod_box
m = lambda n: importlib.import_module("parts."+n)
O, X, Y, Z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)

H = 20                          # centre height added when the turret was designed
PHASE_INDEX = (0.0, 9.47, 0.0, 9.47)  # index pinion tooth phase (degrees) that meshes with the ring at each station
DR = -90                        # the turret drive tower turns 90 degrees: clamp module toward -x, index module toward +x
TX, TZ = 66, 27                 # turret axis relative to slide centre
HOLDERS = ("turning_holder", "probe_holder", "parting_holder", "boring_holder")

def items(zc=-330, c=0, nut_open=False, r_pin=50, station=0, shift=0, drive="N"):
    out, _ = assembly.items(r_pin)
    head = set(out)
    bar = m("way_bar")
    out["bar_front"] = bar.part.translate((40, -180, -770))
    out["bar_rear"] = bar.make(*bar.variants["rear"]).translate((40, -180, -770)).mirror("YZ")
    for n, z in (("front", -782), ("rear", 270)):
        e = m("bed_end_plate")
        out["end_"+n] = e.make(e.variants[n]).translate((0, 0, z))
    cp = m("chip_pan")                  # chip pan sections under the bars, either side of the pickup worm
    out["pan_front"], out["pan_rear"] = (cp.make(*cp.variants[v]).translate((0, 20, 0)) for v in ("front", "rear"))   # +20: built in final y, the shift loop moves it down
    out["spacer"] = m("bed_spacer").part.translate((0, 0, -315))
    jr = m("jn_rail")                                                                                # head-end junction rails (README step 86), final y
    out["jn_rail_a"], out["jn_rail_b"] = (jr.make(*jr.variants[v][:4]).translate((0, 20, 0)) for v in ("a", "b"))   # +20: the shift loop moves it down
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
    pickup_drive(out)
    out["coupling"] = m("coupling").part.translate((0, -140, -64.5+shift))
    out.update(lead_drive(drive))
    at = lambda p: p.translate((0, 0, zc))
    out["saddle"] = at(m("saddle").part)
    k = m("keeper")
    out["keeper_f"] = at(k.make(k.variants["gib_side"]))
    out["keeper_r"] = at(k.make(k.variants["plain"]).mirror("YZ"))
    out["way_gib"] = at(m("way_gib").part)
    for i, (x0, ze) in enumerate(((40, -90), (40, 83), (-70, -90), (-70, 83))):        # felt wipers in the saddle underside
        out[f"wp_felt{i}"] = at(m("wiper_felt").part.translate((x0, -100, ze)))
        out[f"wp_plate{i}"] = at(m("wiper_plate").part.translate((x0, -94, ze)))
    def slide(p):                       # cross-slide frame to lathe frame
        return at(p.rotate(O, X, -90).translate((c-110, -76, 0)))
    out["cross_slide"] = slide(m("cross_slide").part)
    out["cross_gib"] = slide(m("cross_gib").part)
    xp, xf = m("xw_plate").part, m("xw_felt").part
    far = lambda p: p.mirror("YZ").translate((220, 0, 0))          # the slide's far end (x=220)
    out["xw_plate0"], out["xw_plate1"] = slide(xp), slide(far(xp))
    for i, p in enumerate((xf, xf.mirror("XZ"))):                  # felt on both flanks, both ends
        out[f"xw_felt{i}"], out[f"xw_felt{i+2}"] = slide(p), slide(far(p))
    out["cross_nut"] = at(m("cross_nut").part.translate((c, 0, 0)))
    out["cross_screw"] = at(m("cross_screw").part.translate((0, -63, 0)))
    out["x_module"] = at(mod_box((-214, -63, 0), "+x"))                                       # cross slide axis module (README step 82), shaft along +x, face at x -214, drives the cross screw through the coupling
    out["x_cpl"] = at(m("cross_cpl").part.translate((0, -63, 0)))
    out["xbr_p"] = at(m("cross_bracket").part)
    out["xbr_n"] = at(m("cross_bracket").part.mirror("YZ"))
    # xmod_leg / xmod_bar (README step 84) removed 2026-12-16: they clash with the conductor backplate, bars and selector (not checked in step 84); support is open again
    out["xmod_arm"] = at(m("xmod_arm").part)                                                   # support of the cross slide module, attempt 2 (README step 87): outrigger on the saddle -x face
    out["xmod_back"] = at(m("xmod_back").part.translate((0, 0, 0)))
    out["apron"] = at(m("apron").part)
    lb, lf = m("ls_bracket"), m("ls_felt")
    for n, z in (("plus", 35.5), ("minus", -33.5)):                  # lead screw wipers on both sides of the apron
        out["ls_bracket_"+n] = at(lb.make(n))
        out["ls_felt_"+n] = at(lf.part.translate((0, -140, z)))
    s = 3.5 if nut_open else 0
    h = m("half_nut").part
    out["half_p"] = at(h.translate((s, 0, 0)))
    out["half_n"] = at(h.mirror("YZ").translate((-s, 0, 0)))
    cam = m("half_nut_cam")
    # slot radius under the pins: 15 closed, 18.5 open
    out["nut_cam"] = at(cam.part.rotate(O, Z, -cam.sweep if nut_open else 0).translate((0, -140, 30)))
    for k in set(out)-head:
        out[k] = out[k].translate((0, -H, 0))
    out["chip_bin"] = m("chip_bin").part                      # on the bench, final frame
    out["det_resistor"] = m("det_resistor").part.translate((-150, -213.5, 300))   # hold resistor of the chuck detent (README step 65), bench, final frame, behind the head end plate
    ps = m("pan_shim")                                                                      # support blocks under the chip pan sections (README step 78): two per side per end
    for sec, (za, zb) in (("f", (-768, -106)), ("r", (-48, 268))):
        for end, z in (("0", za+40), ("1", zb-70)):
            for v, x in (("low", -80), ("high", 80)):
                out["pan_shim_"+sec+end+v] = ps.make(*ps.variants[v]).translate((x, -240, z))
    for k, z in (("a", 315), ("b", 387)):                                                  # two stoneware cradle blocks under the tube (README step 77)
        out["det_rblock_"+k] = m("det_rblock").part.translate((-150, -240, z))
    out.update(turret(zc, c, station))
    out.update(cross_conductors(zc, c))
    return out

# Cross-slide conductors (README step 50). The turret modules sit on the cross slide, which moves 130 mm against the saddle, and the rule is no flexing cables:
# two strips on the cross slide's +z and -z faces, three bars each, each with a brush shoe on a hanger on the saddle's end face (README steps 50 and 52): +z armature +, armature -,
# index clutch feed; -z clamp clutch feed, index sense, clamp sense (the two modules share the armature pair; the clutch feed chooses).
def cross_conductors(zc, c):
    cs, cb, sh = m("cond_strip"), m("cond_bar"), m("brush_bar")
    R = lambda p: p.rotate(O, Z, 90).rotate(O, Y, -90)
    z0 = zc+78
    hn = m("cs_hanger")
    pos, neg = {}, {}
    for side, tag, nb, sv, bv in ((pos, "", 3, "cross", "shoe_cross"), (neg, "_n", 3, "cross", "shoe_cross")):
        side["cx_strip"] = R(cs.make(*cs.variants[sv])).translate((c+75, -83, z0))
        for k in range(nb):
            side[f"cx_bar{k}"] = R(cb.make(*cb.variants["cross"])).translate((c+70, -83+7.5+9*k, z0))
        side["cx_hanger"] = hn.part.translate((0, 0, zc+90))
        side["cx_shoe"] = sh.make(*sh.variants[bv]).rotate(O, (1, 1, 1), -120).translate((0, -83.5, zc+81))
    out = dict(pos)
    for k, p in neg.items():
        out[k+"_n"] = p.mirror("XY", (0, 0, zc))
    return out

# Thread pickup drive (README step 52): a single start worm (pitch d54, 28:1 to the 28 tooth sleeve wheel, pre-shift y -188, 8 mm below the way bars) on a shaft along x
# under the bars, in two bearing blocks on the bars' outer faces; a 32:16 gear pair at x 104 (speed up 2:1) joins it to an axis module on the +x side at y -152.
# Pre-shift frame (like lead_drive). 25 rpm x 2 / 28 = 1.8 rpm of the sleeve, 33 s per mm.
PK_Y, PK_Z = -188, -77
def pickup_drive(out):
    along = lambda p, x, y: p.rotate(O, Y, 90).translate((x, y, PK_Z))
    w = m("pk_worm")
    out["pk_worm"] = along(w.part, -100, PK_Y)
    blk = m("pk_block").part
    out["pk_block_p"] = blk.translate((70, PK_Y, PK_Z))
    out["pk_block_n"] = blk.translate((70, PK_Y, PK_Z)).mirror("YZ")
    gc, g = m("gear_collar"), m("gear_fixed")
    out["pk_collar_p"] = along(gc.make(*gc.variants["d15"]), 90, PK_Y)
    out["pk_collar_n"] = along(gc.make(*gc.variants["d15"]), -100, PK_Y)
    out["pk_gear_small"] = along(g.make(*g.variants["pk_small"]).rotate(O, Z, 11.25), 104, PK_Y)
    out["pk_gear_big"] = along(g.make(*g.variants["pk_big"]), 104, PK_Y+36)
    out["pk_module"] = mod_box((124, PK_Y+36, PK_Z), "-x")

# Lead screw drive selection (README step 47). Output shaft O (lathe z -40..118) turns the lead screw through the coupling. The sliding dog collar K (keyed on O)
# takes the drive either from the drive sleeve S (a worm wheel, free on O, turned by the stepper axis module through a worm) or from the dog hub H on the thread train shaft T.
# K travels 20 mm: z0 68 (S), 78 (neutral), 88 (T); a crank on a second axis module swings the fork.
WORM_Y, WORM_Z, CRANK_Z, CRANK_R = -140-27.2, 36, 94, 10
def lead_drive(sel="N"):
    th = {"T": 0, "N": 90, "S": 180}[sel] if isinstance(sel, str) else sel
    out = {}
    out["out_shaft"] = m("out_shaft").part.translate((0, -140, -40))
    t = m("drive_shaft")
    out["drive_shaft"] = t.make(*t.variants["t"]).translate((0, -140, 120))
    out["dog_hub"] = m("dog_hub").part.translate((0, -140, 112))
    out["drive_sleeve"] = m("drive_sleeve").part.translate((0, -140, 30))
    b = m("screw_bracket")
    out["bracket_ped"] = b.make(*b.variants["ped"]).translate((0, 0, 44))
    zk = 78+CRANK_R*math.cos(math.radians(th))
    out["dog_collar"] = m("dog_collar").part.translate((0, -140, zk))
    out["crank_fork"] = m("crank_fork").part.translate((0, -140, zk+16))
    # worm path: module on +x, worm shaft pointing -x
    along = lambda p, x, y, z, sgn: p.rotate(O, Y, 90*sgn).translate((x, y, z))
    cp = m("tt_coupling").part
    out["worm_shaft"] = along(m("stp_worm").part, 75, WORM_Y, WORM_Z, -1)
    out["worm_coupling"] = along(cp, 98, WORM_Y, WORM_Z, -1)
    gc = m("gear_collar")
    out["worm_collar"] = along(gc.make(*gc.variants["d15"]), -70, WORM_Y, WORM_Z, -1)
    out["worm_module"] = mod_box((100, WORM_Y, WORM_Z), "-x")
    # crank path: module on -x
    out["crank_shaft"] = along(m("crank_shaft").part, -75, WORM_Y, CRANK_Z, 1)
    out["crank_coupling"] = along(cp, -98, WORM_Y, CRANK_Z, 1)
    a = 180-th
    out["crank"] = m("crank").part.rotate(O, Y, 90).rotate(O, X, a).translate((-40, WORM_Y, CRANK_Z))
    py, pz = CRANK_R*math.sin(math.radians(th)), CRANK_R*math.cos(math.radians(th))
    out["crank_pin"] = m("crank_pin").part.rotate(O, Y, 90).translate((-40, WORM_Y+py, CRANK_Z+pz))
    # home contact (crank angle 0, collar at the train end): the fork block presses a leaf hung from a bracket on the rear bar
    out["crank_bracket"] = m("limit_bracket").part.translate((-40, WORM_Y, CRANK_Z+24))
    out["crank_leaf"] = m("limit_leaf").part.rotate(O, X, 180).translate((-38, WORM_Y, CRANK_Z+24+21.7))
    out["crank_module"] = mod_box((-100, WORM_Y, CRANK_Z), "+x")
    return {k: v for k, v in out.items() if v is not None}

def turret(zc, c, station=0, lift=0.0, phase=None):
    """station: which holder faces the work: 0 turning, 1 probe, 2 parting, 3 boring.
    lift: 0 clamped, or up to 4.2 (body raised on its springs, clamp nut backed off 4.5 mm so the Vee ridges clear the grooves).
    phase: rotation (degrees) of the clamp and index pinions about their own axes, to mesh the teeth."""
    place = lambda p: p.translate((c+TX, -40-H, zc+TZ))
    spin = lambda p, a: p.rotate(O, Y, a)
    if phase is None:
        phase = (11.25, PHASE_INDEX[station])
    up = lambda p, dy: p.translate((0, dy, 0))
    ax = lambda p: p.rotate(O, X, -90)                          # part z axis -> turret +y
    dy = lift or 0.1                                            # body height above its nominal seat: 0.1 clamped on the Vee flanks, 4.2 lifted
    nut_y = 85 + dy + (0.4 if lift else 0.0)
    t = {"t_base": place(m("turret_base").part), "t_post": place(m("turret_post").part),
         "t_nut": place(up(ax(m("turret_gnut").part), nut_y)),
         "t_locknut": place(m("turret_nut").part.translate((0, 111, 0))),
         "t_ring": place(up(spin(ax(m("index_ring").part), -90*station), 64+dy)),
         "t_bridge": place(spin(m("turret_bridge").part, DR).translate((0, 109, 0))),
         "t_strip_p": place(spin(m("tw_strip").make(1), DR).translate((0, 109, 0))),
         "t_strip_n": place(spin(m("tw_strip").make(-1), DR).translate((0, 109, 0))),
         "t_body": place(up(spin(m("turret_body").part, -90*station), dy))}
    cyl_y = lambda x, y, l, z=0: place(cq.Workplane().add(cq.Solid.makeCylinder(2, l, cq.Vector(x, y, z), cq.Vector(0, 1, 0))))
    t["t_dowel0"], t["t_dowel1"] = [place(spin(cq.Workplane().add(cq.Solid.makeCylinder(2, 10, cq.Vector(0, 58+dy, z), cq.Vector(0, 1, 0))), -90*station)) for z in (-22, 22)]
    t["t_dowel2"] = cyl_y(0, 105, 6, 10)
    sp = m("turret_spring")
    for i, (x, z) in enumerate(m("turret_base").SPRING):
        t[f"t_spring{i}"] = place(sp.make(12+dy).translate((x, 10, z)))
    pin = m("turret_pinion")
    for name, var, mz, cd, ph in (("t_cpinion", "clamp", 31.5, 31.5, phase[0]), ("t_ipinion", "index", -53.0, 53.0, phase[1])):
        g = pin.make(*pin.variants[var]).rotate(O, Z, ph)
        g = g.rotate(O, X, 90).translate((-mz, 123, 0))               # z 0 at the module face y 108, shaft pointing down
        t[name] = place(g)
        t[name+"_module"] = place(mod_box((-mz, 123, 0), "-y"))
    for i, (name, a) in enumerate(zip(HOLDERS, (0, 90, 180, 270))):
        t[name] = place(up(spin(m(name).part, a-90*station), dy))
        if i == 0:                      # referenced cutting bit, for reach and clearance
            t["bit"] = place(up(spin(cq.Workplane().box(10, 10, 55, centered=False)
                                  .translate((-56, 50, 8)), -90*station), dy))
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
    if {a, b} & {"t_post"} and ({a, b} & {"t_base", "t_nut", "t_locknut"}):
        return True                       # tower post thread in the base's tapped hole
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
    for z in (zc-70, zc):                # the keepers' third bolt (+70) went with the trimmed front end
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

MOVING = {"cx_strip", "cx_bar0", "cx_bar1", "cx_bar2", "cx_hanger", "cx_shoe", "cx_strip_n", "cx_bar0_n", "cx_bar1_n", "cx_bar2_n", "cx_hanger_n", "cx_shoe_n", "ls_bracket_plus", "ls_bracket_minus", "ls_felt_plus", "ls_felt_minus", "xw_plate0", "xw_plate1", "xw_felt0", "xw_felt1", "xw_felt2", "xw_felt3", "wp_felt0", "wp_felt1", "wp_felt2", "wp_felt3", "wp_plate0", "wp_plate1", "wp_plate2", "wp_plate3", "saddle", "keeper_f", "keeper_r", "way_gib", "cross_slide", "cross_gib", "cross_nut",
          "cross_screw", "xbr_p", "xbr_n", "apron", "half_p", "half_n", "nut_cam",
          "t_base", "t_post", "t_nut", "t_locknut", "t_ring", "t_bridge", "t_body", "bit", "t_dowel0", "t_dowel1", "t_dowel2",
          "t_spring0", "t_spring1", "t_spring2", "t_spring3", "t_cpinion", "t_ipinion", "t_cpinion_module", "t_ipinion_module", *HOLDERS}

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
    screw = {"lead_screw", "thrust_sleeve", "sleeve_gear", "pk_worm", "coupling", "drive_shaft"}
    for sh in (-2, 0, 2):
        print(f"screw shifted {sh}: overlaps", [o for o in overlaps(items(-158, 0, shift=sh), screw) if o[:2] not in seen])
    print("head centre point z:", round(m("head_centre").part.val().BoundingBox().zmin, 1))
    print("tailstock alone and on bed:", clash(-330, 0, tailstock()))
    # (name, tip, quill extension, saddle z, cross position); bit radius = c + 10
    for name, tip, ext, zc, c in (
            ("long work, tool at tail end, d40", -480, 168.14, -563, 10),
            ("long work, tool at tail end, d95", -480, 168.14, -563, 37.5),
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
    # the saddle must be wholly tailward of the steady: zc <= z of steady - 141 (the conductor hanger sticks out 11 mm; it was 130 before README step 50)
    for d, zs, zc, c in ((95, -300, -441, 37.5), (95, -300, -436, 37.5), (95, -300, -570, 37.5),
                         (46, -330, -471, 13), (46, -330, -570, 13), (20, -243, -384, 0)):
        print(f"steady d{d} at {zs}, saddle {zc}:", clash(zc, c, steady(zs, d)))
    bar = items()["bar_front"].val().BoundingBox()
    print("tailstock base tail face at long work:", round(tailstock()["ts_base"].val().BoundingBox().zmin, 1),
          "bed bar ends:", round(bar.zmin, 1))

