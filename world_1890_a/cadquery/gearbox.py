# Thread gearbox in lathe coordinates. a: stage A choice (0..2), b: stage B choice (0..1).
import importlib, math, itertools
import cadquery as cq
import lathe, shifters
from parts.gearbox_plate import S1, S2, S3, IDLER, ties, mounts
m = lambda n: importlib.import_module("parts."+n)
SPINDLE = (0, 0)
A = (("a63", "a63", 314), ("a54", "a72", 356), ("a77", "a49", 398))      # driver, driven, z of the driver
B = (("b48", "b48", 430), ("b32", "b64", 458))
# The driven gears of each stage are one sliding cluster (parts/cluster.py): pitch 28 against the drivers' 42 in stage A,
# 14 against 28 in stage B, so moving it by 14 mm steps puts the chosen pair in line and the others out of mesh.
CLUSTER = {"a": (A, S1, S2, 28, 14, "a"), "b": (B, S2, S3, 14, 14, "b")}     # pairs, driver shaft, cluster shaft, cluster pitch, shift per step, variant
teeth = lambda part, v: m(part).TEETH[v] if part == "gear_free" else m(part).variants[v][0]
angle = lambda p, q: math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))

def mesh_turn(prev_turn, zp, zn, p, q):
    """rotation of the driven gear so its teeth sit in the driver's gaps."""
    phi = angle(p, q)
    frac = ((phi-prev_turn)/(360/zp)) % 1
    return phi+180+(360/zn)*(0.5+frac)

def items(a=0, b=0):
    out = {}
    def gear(name, part, v, at, z, turn):
        g = m(part)
        out[name] = g.make(*g.variants[v]).rotate((0, 0, 0), (0, 0, 1), turn).translate((*at, z))
    zs, zi, zin = teeth("gear_fixed", "spindle"), teeth("gear_free", "idler"), teeth("gear_fixed", "input")
    gear("g_spindle", "gear_fixed", "spindle", SPINDLE, 284, 0)
    ti = mesh_turn(0, zs, zi, SPINDLE, IDLER)
    gear("g_idler", "gear_free", "idler", IDLER, 284, ti)
    gear("g_input", "gear_fixed", "input", S1, 284, mesh_turn(ti, zi, zin, IDLER, S1))
    cl = m("cluster")
    for (pairs, p, q, cp, step, var), sel in zip(CLUSTER.values(), (a, b)):
        tag = var
        for i, (drv, dvn, z) in enumerate(pairs):
            gear(f"{tag}{i}_drive", "gear_fixed", drv, p, z, 0)
        drv, dvn, z = pairs[sel]
        zc = pairs[0][2]+step*sel                       # origin of the cluster: gear `sel` is in line with its driver
        turn = mesh_turn(0, teeth("gear_fixed", drv), teeth("gear_free", dvn), p, q)
        out[f"{tag}_cluster"] = cl.make(*cl.variants[var]).rotate((0, 0, 0), (0, 0, 1), turn).translate((*q, zc))
        out.update(shifters.items(tag, zc))
    sh = m("gearbox_shaft")
    out["shaft1"] = sh.make(*sh.variants["input"]).translate((*S1, 282))
    out["shaft2"] = sh.make(*sh.variants["middle"]).translate((*S2, 300))
    ds = m("drive_shaft")
    out["drive_shaft"] = ds.make(*ds.variants["t"]).translate((0, -160, 120))
    pl = m("gearbox_plate")
    out["plate_a"] = pl.make(True).translate((0, 0, 300))
    out["plate_b"] = pl.make(False).translate((0, 0, 496))
    for n, (x, y) in itertools.chain(((f"a{i}", p) for i, p in enumerate((S1, S2, S3))),
                                     ((f"b{i}", p) for i, p in enumerate((S1, S2, S3)))):
        bush = m("shaft_bush").part
        out["bush_"+n] = (bush.translate((x, y, 300)) if n[0] == "a"
                          else bush.mirror("XY").translate((x, y, 506)))
    out["stud"] = m("idler_stud").part.rotate((0, 0, 0), (0, 1, 0), 180).translate((*IDLER, 300))
    sp = m("gearbox_spacer")
    for i, p in enumerate(ties):
        out[f"tie{i}"] = sp.make(sp.variants["tie"]).translate((*p, 310))
    for i, p in enumerate(mounts):
        out[f"mount{i}"] = sp.make(sp.variants["mount"]).translate((*p, 280))
    col = m("gear_collar").make()
    for n, p, zs in (("s1", S1, (486, 508)), ("s2", S2, (486, 508)), ("s3", S3, (288, 310))):
        for i, z in enumerate(zs):
            out[f"collar_{n}_{i}"] = col.translate((*p, z))
    # sleeves fill whatever is left between the inner faces of the plates
    used = {"s1": (S1, [(z, z+12) for *_, z in A] + [(486, 496)]),
            "s2": (S2, [(314, 426)] + [(z, z+12) for *_, z in B] + [(486, 496)]),
            "s3": (S3, [(310, 320), (430, 486)])}
    sl = m("gear_spacer")
    for n, (p, taken) in used.items():
        z = 310
        for i, (lo, hi) in enumerate(sorted(taken)+[(496, 496)]):
            if lo-z > 0.01:
                out[f"sleeve_{n}_{i}"] = sl.make(lo-z).translate((*p, z))
            z = hi
    out["sleeve_in"] = sl.make(2).translate((*S1, 296))
    foot = m("plate_foot").part
    out["foot"] = foot.translate((-36, -240, 506))
    return out

if __name__ == "__main__":
    base = lathe.items()
    gb = items()
    full = {k: v for k, v in base.items() if k != "drive_shaft"}
    full.update(gb)
    print("invalid or multi-solid:", [k for k, v in gb.items() if not v.val().isValid() or len(v.solids().vals()) != 1])
    print("overlaps involving gearbox parts:", list(lathe.overlaps(full, set(gb))))
    for (p, q, za, zb, what) in ((SPINDLE, IDLER, 40, 30, "spindle-idler"), (IDLER, S1, 30, 40, "idler-input")):
        print(what, "centre distance", round(math.dist(p, q), 2), "should be", 0.75*(za+zb))
    for pairs, p, q in ((A, S1, S2), (B, S2, S3)):
        for drv, dvn, _ in pairs:
            print(f"{drv}-{dvn}: teeth sum x 0.75 = {0.75*(teeth('gear_fixed', drv)+teeth('gear_free', dvn))}, shafts {math.dist(p, q):.2f}")
    for i, (a, fa, _) in enumerate(A):
        for j, (b, fb, _) in enumerate(B):
            r = teeth("gear_fixed", a)/teeth("gear_free", fa)*teeth("gear_fixed", b)/teeth("gear_free", fb)
            print(f"stage A {i}, B {j}: ratio {r:.5f}, pitch {4*r:.4f}")
