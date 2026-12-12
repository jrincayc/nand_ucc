# Mounts of the axis modules (module 125 x 80 x 80 from modenv.mod_box where refitted): lift screw, boom screw (gear chain), wrist roll, latch screws.
import importlib, math
import cadquery as cq
from modenv import mod_box
m = lambda n: importlib.import_module("parts."+n)
_phase = {}

def env(x, y, z, dx=100, dy=80, dz=80):
    return cq.Workplane().box(dx, dy, dz, centered=False).translate((x, y, z))

def stub(d, l, p, axis):
    return cq.Workplane().add(cq.Solid.makeCylinder(d/2, l, cq.Vector(*p), cq.Vector(*axis)))

def lift_module():
    """column frame (z absolute). Four posts on the top plate carry the module above the screw end (850)."""
    pst = m("stand_post")
    out = {"mod_lift": mod_box((-60, 0, 850), "-z")}
    for i, (x, y) in enumerate(((-92, -35), (-92, 35), (-40, -35), (-40, 35))):
        out[f"mod_lift_post{i}"] = pst.make(*pst.variants["lift_mod"]).translate((x, y, 805))
    return out

def gx(g, y, z, x0, ph=0):
    """gear along x (width along +x from x0), centre (y, z), turned ph degrees."""
    return g.rotate((0, 0, 0), (0, 0, 1), ph).rotate((0, 0, 0), (0, 1, 0), 90).translate((x0, y, z))

def chain(g_a, g_b, ya, yb, z, x0, ph_a):
    key = (id(g_a), id(g_b), ya, yb)
    if key not in _phase:
        a = gx(g_a, ya, z, x0, ph_a)
        step = 360.0/(g_b.val().BoundingBox().xlen and 1)
        for k in range(0, 720):
            ph = k*0.25
            b = gx(g_b, yb, z, x0, ph)
            if a.val().intersect(b.val()).Volume() < 0.5:
                _phase[key] = ph
                break
        else:
            raise RuntimeError("no mesh phase")
    return _phase[key]

def boom_drive(zc):
    """column frame: gear chain in the 20 gap between carriage face (x -20) and boom flange (x 0), axis height zc. A on the screw stub (y 0), idlers B, C, D, E on the module shaft."""
    g, ip = m("gear_fixed"), m("idler_pin")
    a, c20, c30 = g.make(*g.variants["bm20"]), g.make(*g.variants["bm20"]), g.make(*g.variants["bm35"])
    x0 = -14
    yb, yc, yd, ye = -40, -80, -120, -175
    pa = 0
    pb = chain(c20, c20, 0, yb, zc, x0, pa)
    pc = chain(c20, c20, yb, yc, zc, x0, pb)
    pd = chain(c20, c20, yc, yd, zc, x0, pc)
    pe = chain(c20, c30, yd, ye, zc, x0, pd)
    out = {"bm_a": gx(a, 0, zc, x0, pa), "bm_b": gx(c20, yb, zc, x0, pb), "bm_c": gx(c20, yc, zc, x0, pc),
           "bm_d": gx(c20, yd, zc, x0, pd), "bm_e": gx(c30, ye, zc, x0, pe),
           "bm_stub": stub(10, 20, (-20, ye, zc), (1, 0, 0)),
           "bm_module": mod_box((-20, ye, zc), "+x")}
    for i, y in enumerate((yb, yc, yd)):
        out[f"bm_pin{i}"] = ip.part.rotate((0, 0, 0), (0, 1, 0), 90).translate((-20, y, zc))
    return out

def roll_drive(xa, zc):
    """column frame: ring gear on the wrist head (done in the head part), pinion on the module's d15 shaft, bracket on the foot's +y side. Roll axis x = xa+80-20."""
    g, br, bu = m("gear_fixed"), m("mod_bracket"), m("col_bush")
    xr = xa+80-20
    zt = zc-240                                       # foot underside, bracket plate top
    out = {"rl_bracket": br.part.translate((xr, 50, zt)),
           "rl_module": mod_box((xr, 97.5, zt), "-z"),
           "rl_shaft": stub(15, 41, (xr, 97.5, zt-41), (0, 0, 1)),
           "rl_bush": bu.make(*bu.variants["tt_top"]).translate((xr, 97.5, zt-12)),
           "rl_pinion": g.make(*g.variants["roll_pinion"]).rotate((0, 0, 0), (0, 0, 1), roll_phase()).translate((xr, 97.5, zc-281))}
    return out

def roll_phase():
    if "roll" not in _phase:
        g = m("gear_fixed"); h = m("wrist_head").part.translate((0, 0, 0))
        pin = g.make(*g.variants["roll_pinion"])
        for k in range(0, 720):
            ph = k*0.25
            q = pin.rotate((0, 0, 0), (0, 0, 1), ph).translate((0, 97.5, 0))
            if h.val().intersect(q.val()).Volume() < 0.5:
                _phase["roll"] = ph
                break
    return _phase["roll"]

def hub_module():
    """hub frame (arm base or wrist half, underside z=0): module behind the latch screw stub (y 140..165), on two posts from the hub end face."""
    pst = m("stand_post")
    out = {"mod_latch": mod_box((0, 168, 12), "-y")}
    for i, x in enumerate((-22, 22)):
        out[f"mod_latch_post{i}"] = pst.make(*pst.variants["hub_mod"]).rotate((0, 0, 0), (1, 0, 0), -90).translate((x, 140, 12))
    return out

if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    for name, d in (("lift", lift_module()), ("boom", boom_drive(155)), ("roll", roll_drive(530, 155)), ("hub", hub_module())):
        for k, p in d.items():
            s = p.val()
            if not s.isValid() or len(p.solids().vals()) != 1:
                print("invalid or multi-solid:", name, k)
        mass = sum(p.val().Volume() for p in d.values())*7.85e-6
        print(name, f"{mass:.1f} kg (module envelope as steel)")
