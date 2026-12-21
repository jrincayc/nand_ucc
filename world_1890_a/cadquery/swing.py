# Arm swung over the lathe to a tool job: turntable angle, boom extension, wrist roll and lift are solved from the target point; overlaps with the lathe, stations and dock.
import importlib, math, sys
import cadquery as cq
import arm, lathe, stations, spreader
m = lambda n: importlib.import_module("parts."+n)
OFFS = {"driver": 105, "key": 78, "brush": -15}
BODY = {"driver": ("drv_body", 30), "key": ("key_body", 80), "brush": ("brush_body", 100)}
STAT = ("arm_base", "arm_slide", "arm_screw", "arm_deck", "arm_ring", "arm_pin", "pin", "pin_ins", "turn_", "tt_", "mod_latch")
def stationary(k):
    return k.startswith(STAT) and k != "turn_brush_bar"

def to_dock(X, Z):
    return X-stations.DOCK[0], -(Z-stations.DOCK[1])

def pose(X, Z, ybody, var, pitch, label, dirx=1):
    if var in OFFS:
        X = X-dirx*OFFS[var]                # tool axis is this far along the body x axis
    xd, yd = to_dock(X, Z)
    R = math.hypot(xd, yd); th = math.degrees(math.atan2(yd, xd))
    ext = R-610
    roll = -th if abs(th) <= 90 else 180-th if th > 0 else -180-th      # body axis along the lathe x
    if var in OFFS and (dirx < 0) != (abs(th) > 90):
        roll += 180 if roll <= 0 else -180
    zb_dock = ybody-(stations.DOCKY)                                    # body bottom in the dock frame
    z0 = m("seat_pad").make(*m("seat_pad").variants["dock"]).val().BoundingBox().zmax
    edge = pitch/2+11-1
    t0 = arm.tool(0, ext, roll, var, 0, edge)
    zbot0 = (t0[BODY[var][0]].val().BoundingBox().zmin+BODY[var][1] if var in BODY else t0["grip_body"].val().BoundingBox().zmin) + z0+91.5+stations.DRUM
    lift = zb_dock-zbot0
    ok = 0 <= lift <= arm.TRAVEL and 0 <= ext <= arm.EXT
    print(f"{label}: body x along lathe {'+x' if math.cos(math.radians(th+roll)) > 0 else '-x'}; R {R:.1f} turntable {th:.1f} deg, ext {ext:.1f}, roll {roll:.1f}, lift {lift:.1f}  {'in range' if ok else 'OUT OF RANGE'}")
    if not ok:
        return
    a = stations.arm_dock(0, lift, ext)
    t = arm.tool(lift, ext, roll, var, 0, edge)
    for k, p in t.items():
        a["tool_"+k] = p.translate((0, 0, z0+91.5+stations.DRUM))
    out = {}
    for k, p in a.items():
        q = p if stationary(k) else p.rotate((0, 0, 0), (0, 0, 1), th)
        out["arm_"+k] = stations.to_lathe(q, stations.DOCK[0], stations.DOCKY, stations.DOCK[1])
    return out

def clash(armp, world, tag):
    bad = []
    for a, pa in armp.items():
        if a.startswith(("arm_arm_base", "arm_arm_slide")):
            continue
        A = pa.val().BoundingBox()
        for b, pb in world.items():
            B = pb.val().BoundingBox()
            if (A.xmin > B.xmax or B.xmin > A.xmax or A.ymin > B.ymax or B.ymin > A.ymax or A.zmin > B.zmax or B.zmin > A.zmax):
                continue
            v = pa.val().intersect(pb.val()).Volume()
            if v > 0.5 and not (v < 1700 and "stud" in b):
                bad.append((a, b, round(v, 1)))
    print(f"  {tag}: overlaps {bad}")
    return bad

def keys():
    st0 = lathe.steady(-700); it = lathe.items(); ts = lathe.tailstock(-480)
    world = {**it, **ts, **st0, **stations.items(arm=False)}
    wb = it["worm"].val().BoundingBox()
    zc = (wb.zmin+wb.zmax)/2
    print("worm bbox", [round(v, 1) for v in (wb.xmin, wb.xmax, wb.ymin, wb.ymax, wb.zmin, wb.zmax)])
    # key tip at x 24 (the slot at the +x end of the worm is 5 deep from x 29); key axis at y 68, key points along -x
    p = pose(24.2, zc, 118, "key", 0, "chuck key", -1)
    if p: clash(p, world, "chuck key")

PICK = {"gripper_bar": ("barpad", 39, 33, "grip_body", 0), "gripper_disc": ("disc", 100, 33, "grip_body", 0),
        "spreader_tail": ("fork_tail", 65, 30, "grip_body", 0), "spreader_steady": ("fork_steady", 85, 30, "grip_body", 0),
        "driver": ("driver", 100, 0, "drv_body", 30), "key": ("key", 100, 0, "key_body", 80), "brush": ("brush", 100, 0, "brush_body", 100)}

def pickups():
    import stands, math
    rack = stands.rack(); it = lathe.items(); base = {**it, **lathe.tailstock(-480), **lathe.steady(-700), **stations.items(arm=False)}
    z0 = m("seat_pad").make(*m("seat_pad").variants["dock"]).val().BoundingBox().zmax
    for name, phi in stands.ARC.items():
        if "only" in sys.argv and name != sys.argv[-1]: continue
        var, edge, jaws, body, off = PICK[name]
        zb_lathe = stations.BENCH+12-stands.stand_zt(name)
        zb_dock = zb_lathe-stations.DOCKY
        ext = stands.rad(name)-610
        t0 = arm.tool(0, ext, 0, var, jaws, edge)
        zbot0 = t0[body].val().BoundingBox().zmin+off + z0+91.5+stations.DRUM
        lift = zb_dock-zbot0
        ok = 0 <= lift <= arm.TRAVEL
        print(f"pick {name}: body bottom y {zb_lathe:.1f}, turntable {phi}, ext {ext}, roll 0, lift {lift:.1f} {'in range' if ok else 'OUT OF RANGE'}")
        if not ok: continue
        a = stations.arm_dock(0, lift, ext)
        t = arm.tool(lift, ext, 0, var, jaws, edge)
        for k, p in t.items():
            a["tool_"+k] = p.translate((0, 0, z0+91.5+stations.DRUM))
        out = {}
        for k, p in a.items():
            q = p if stationary(k) else p.rotate((0, 0, 0), (0, 0, 1), phi)
            out["arm_"+k] = stations.to_lathe(q, stations.DOCK[0], stations.DOCKY, stations.DOCK[1])
        world = dict(base)
        world.update({k: v for k, v in rack.items() if not (k.startswith(name+".") and (".tool_" in k or ".grip" in k or ".jaw" in k or ".drv_" in k or ".key_" in k or ".brush_" in k))})
        clash(out, world, name)

def brushing():
    """chip brush over the bed, the bench beside it and the turret (README step 57); tips on the surface. Saddle parked at the head end, tailstock and steady rest at the tail end;
    the dock position reaches the bed from z -946 to 166 at x 0 (reach 610 to 930 from the dock); beyond that the car would have to move."""
    stn = stations.items(arm=False)
    # (saddle zc, tailstock tip, steady z) per pose: found by search in step 93; the three stand on the bars in the order tail end -> head end,
    # saddle z zc-90..zc+101, tailstock z tip-307..tip, steady z-40..z, and cannot pass one another. None: no consistent parking exists.
    PARK = {"bar tops z -400": (-150, -458, -300), "brush into the chip bin z -715": (-550, -90, -404), "bench at the pan low edge z -150": (-520, -100, -640),
            "bench at the pan low edge z -400": None, "cross slide top z -158": None, "turret top z -158": None, "bench at the pan low edge z -250": None}
    for lab, X, Z, ytip in (("bar tops z -400", 0, -400, -120), ("bench at the pan low edge z -400", -149, -400, -240), ("brush into the chip bin z -715", -149, -715, -238), ("bench at the pan low edge z -250", -145, -250, -240),
                            ("bench at the pan low edge z -150", -145, -150, -240), ("bench at the pan low edge z 0", -145, 0, -240), ("cross slide top z -158", 0, -158, 25), ("turret top z -158", 0, -158, 130)):
        p = pose(X, Z, ytip+156, "brush", 0, lab, 1)
        if not p: continue
        pk = PARK.get(lab, (-158, -480, -640))
        if pk is None:
            print(f"  {lab}: no consistent parking of saddle, tailstock and steady"); continue
        w = {**lathe.items(pk[0], 0), **lathe.tailstock(pk[1]), **lathe.steady(pk[2]), **stn}
        clash(p, w, f"{lab} [saddle {pk[0]}, tail tip {pk[1]}, steady {pk[2]}]")

def drivers():
    st0 = lathe.steady(-700); it = lathe.items()
    for tip in (-250, -350, -600):
        ts = lathe.tailstock(tip)
        world = {**it, **ts, **st0, **stations.items(arm=False)}
        for lab, X, d in ((f"tail tip {tip} bolt +x", 79, 1), (f"tail tip {tip} bolt -x", -79, -1)):
            p = pose(X, tip-230, 208, "driver", 0, lab, d)
            if p: clash(p, world, lab)
    for zs in (-150, -450, -700):
        st = lathe.steady(zs)
        world = {**it, **lathe.tailstock(-250 if zs < -450 else -480), **st, **stations.items(arm=False)}
        for lab, X, d in ((f"steady z {zs} bolt +x", 125, 1), (f"steady z {zs} bolt -x", -125, -1)):
            p = pose(X, zs-20, 208, "driver", 0, lab, d)
            if p: clash(p, world, lab)

if __name__ == "__main__":
    if "pickups" in sys.argv:
        pickups(); sys.exit()
    if "brush" in sys.argv:
        brushing(); sys.exit()
    if "keys" in sys.argv:
        keys(); sys.exit()
    if "drivers" in sys.argv:
        drivers(); sys.exit()
    # parkings (saddle zc, tailstock tip, steady z) chosen so that the three stand clear of each other and of the arm (README step 95)
    stn = stations.items(arm=False)
    def world_of(zc, tip, zs):
        return {**lathe.items(zc, 0), **lathe.tailstock(tip), **lathe.steady(zs), **stn}
    jobs = [("tailstock studs", -7, -676.996, 32, "fork_tail", 110, (-150, -440, -300)), ("steady studs", 0, -320, 177, "fork_steady", 150, (-150, -440, -300))]
    for lab, X, Z, yb, var, pitch, pk in jobs:
        p = pose(X, Z, yb, var, pitch, lab)
        if p:
            clash(p, world_of(*pk), lab)
    for tip, pk in ((-200, (-615, -200, -150)), (-350, (-150, -350, -300))):
        lab = f"tailstock tip {tip}"
        p = pose(-7, tip-197, 32, "fork_tail", 110, lab)
        if p: clash(p, world_of(*pk), lab)
    for zs, pk in ((-150, (-615, -200, -150)), (-680, (-150, -365, -680))):
        lab = f"steady z {zs}"
        p = pose(0, pk[2]-20, 177, "fork_steady", 150, lab)
        if p: clash(p, world_of(*pk), lab)
