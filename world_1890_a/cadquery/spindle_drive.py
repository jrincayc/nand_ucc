# Two-speed spindle drive in lathe coordinates:
# motor - belt 45:225 - countershaft - gears 48:48 or 24:72 - jackshaft - flat belt 1:1 - spindle.
import importlib, math
import cadquery as cq
import lathe, gearbox, shifters
from parts.drive_plate import J, C, ties, feet
m = lambda n: importlib.import_module("parts."+n)
MOTOR_RPM = (500, 1500)                  # ASSUMED motor speed range
MOTOR = (590, -49.8)                     # main motor shaft: see motor_mount()
PAIRS = (("d48", "d48", 220), ("d24", "d72", 264))        # high, low; driver z. The driven pair is the sliding cluster "s" (pitch 22 against 44)

def cylz(d, p, z, l):
    return cq.Workplane().add(cq.Solid.makeCylinder(d/2, l, cq.Vector(*p, z), cq.Vector(0, 0, 1)))

def belt(p, q, r, z, width, t=5):
    """equal pulleys: a stadium-shaped loop."""
    a = math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))
    L = math.dist(p, q)
    loop = lambda r: (cq.Workplane().center(L/2, 0).slot2D(L+2*r, 2*r).extrude(width))
    return loop(r+t).cut(loop(r)).rotate((0, 0, 0), (0, 0, 1), a).translate((*p, z))

def items(sel=0):
    out = {}
    fx, fr = m("gear_fixed"), m("gear_free")
    for i, (drv, dvn, z) in enumerate(PAIRS):
        out[f"sd_drive{i}"] = fx.make(*fx.variants[drv]).translate((*C, z))
    cl = m("cluster")
    drv, dvn, z = PAIRS[sel]
    turn = gearbox.mesh_turn(0, fx.variants[drv][0], fr.variants[dvn][0], C, J)
    out["sd_cluster"] = cl.make(*cl.variants["s"]).rotate((0, 0, 0), (0, 0, 1), turn).translate((*J, PAIRS[0][2]+22*sel))
    out.update(shifters.items("s", PAIRS[0][2]+22*sel))
    sh = m("gearbox_shaft")
    out["jackshaft"] = sh.make(*sh.variants["jack"]).translate((*J, 124))
    out["countershaft"] = sh.make(*sh.variants["counter"]).translate((*C, 200))
    plate = m("drive_plate")
    out["sd_plate0"] = plate.make(True).translate((0, 0, 200))
    out["sd_plate1"] = plate.make(False).translate((0, 0, 330))
    bush = m("shaft_bush").make(25, 12)
    col, sl = m("gear_collar").make(25), m("gear_spacer")
    for n, p in (("j", J), ("c", C)):
        out[f"sd_bush_{n}0"] = bush.translate((*p, 200))
        out[f"sd_bush_{n}1"] = bush.mirror("XY").translate((*p, 342))
        out[f"sd_collar_{n}0"] = col.translate((*p, 320))
        out[f"sd_collar_{n}1"] = col.translate((*p, 344))
        taken = [(320, 330)] + ([(220, 300)] if n == "j" else [(z, z+20) for *_, z in PAIRS])
        z = 212
        for i, (lo, hi) in enumerate(sorted(taken)):
            if lo-z > 0.01:
                out[f"sd_sleeve_{n}{i}"] = sl.make(lo-z, 25).translate((*p, z))
            z = hi
    pu = m("drive_pulley")
    out["jack_pulley"] = pu.make(*pu.variants["jack"]).translate((*J, 124))
    out["counter_pulley"] = pu.make(*pu.variants["counter"]).translate((*C, 360))
    out["motor_pulley"] = pu.make(*pu.variants["motor"]).translate((*MOTOR, 360))
    sp = m("gearbox_spacer")
    for i, p in enumerate(ties):
        out[f"sd_tie{i}"] = sp.make(sp.variants["drive"]).translate((*p, 212))
    pf = m("plate_foot")
    foot = pf.make(*pf.variants["slot"])
    for i, x in enumerate((J[0], C[0])):
        out[f"sd_foot{i}0"] = foot.mirror("XY").translate((x, -240, 200))
        out[f"sd_foot{i}1"] = foot.translate((x, -240, 342))
    out["flat_belt"] = belt((0, 0), J, 50.05, 125, 68)
    out.update(motor_mount())
    return out

MX, MY = 590, -49.8                   # main motor shaft, lathe x, y (frame d260 sits on the bench in a V)
BENCH = -240
def motor_mount():
    """main motor (envelope only: d260 x 172, 24 kg), sled, V cradles, clamps, tension post, drive jack posts."""
    t = {}
    t["motor"] = cylz(260, (MX, MY), 403, 172).union(cylz(19, (MX, MY), 360, 43))
    t["mot_sled"] = m("mot_sled").part.translate((MX-200, BENCH, 403))
    for i, z in enumerate((418, 523)):
        t[f"mot_vee{i}"] = m("mot_vee").part.translate((MX, BENCH+30, z))
        t[f"mot_clamp{i}"] = m("mot_clamp").part.translate((MX, MY+130, z+20-22.5))
        for s, x in enumerate((-150, 150)):                # studs: bought threaded rod
            t[f"mot_stud{i}{s}"] = cq.Workplane().add(cq.Solid.makeCylinder(8, MY+130+22-(BENCH+30+62), cq.Vector(MX+x, BENCH+30+62, z+20)+cq.Vector(0, 0, 0), cq.Vector(0, 1, 0)))
    pst = m("mot_post")
    t["mot_post"] = pst.make(*pst.variants["pull"]).translate((MX+300, BENCH, 403+87.5-35))
    for i, z in enumerate((206, 336)):
        t[f"jack_post{i}"] = pst.make(*pst.variants["push"]).translate((140, BENCH, z-35))
    return t

if __name__ == "__main__":
    full = lathe.items()
    full.update(gearbox.items())
    sd = items()
    full.update(sd)
    print("invalid or multi-solid:", [k for k, v in sd.items() if not v.val().isValid() or len(v.solids().vals()) != 1])
    print("overlaps involving drive parts:", list(lathe.overlaps(full, set(sd))))
    fx, fr = m("gear_fixed"), m("gear_free")
    for drv, dvn, _ in PAIRS:
        a, b = fx.variants[drv][0], fr.variants[dvn][0]
        lo, hi = (n/5*a/b for n in MOTOR_RPM)
        print(f"{drv}-{dvn}: centres {a+b} (shafts {math.dist(J, C):.0f}), spindle {lo:.0f} to {hi:.0f} rpm")
