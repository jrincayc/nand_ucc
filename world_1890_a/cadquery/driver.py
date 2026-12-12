# Nut driver tool: body, spring-loaded spindle, wheel and pinion, bushes, and an envelope for the axis module under the gear block.
# Frame as the gripper: body main block bottom z=0, top z=40, centre x=y=0. Spindle at x=105, tip 300 below z=0.
import importlib, math
import cadquery as cq
from modenv import mod_box
m = lambda n: importlib.import_module("parts."+n)
TIP = 300               # tip below z=0 when the spring has pushed the spindle down (the gear block, 30 deeper, must clear the steady studs, 175 above the base)
FLOAT = 10              # spindle travel up (the hub is 70.2 above z=0, the stop nut top is 56 + travel)

def driver(lift_tip=0):
    """lift_tip: how far the tip has been pushed up (0..15)."""
    g, b = m("gear_fixed"), m("col_bush")
    out = {"drv_body": m("drv_body").part,
           "drv_spindle": m("drv_spindle").part.translate((105, 0, -TIP+lift_tip)),
           "drv_wheel": g.make(*g.variants["drv2_wheel"]).translate((105, 0, 4)),
           "drv_pinion": g.make(*g.variants["drv2_pinion"]).rotate((0, 0, 0), (0, 0, 1), 360/22/2).translate((162, 0, 4)),
           "drv_bush_top": b.make(*b.variants["drive"]).translate((105, 0, 20)),
           "drv_bush_bot": b.make(*b.variants["drive"]).translate((105, 0, -30)),
           "drv_stub": cq.Workplane().add(cq.Solid.makeCylinder(5, 46, cq.Vector(162, 0, -30))),        # output shaft of the axis module
           "drv_module": mod_box((162, 0, -30), "+z")}  # axis module (MODULE.md) hanging under the gear block, shaft up through the floor
    return out

def check():
    d = driver()
    for k, p in d.items():
        s = p.val()
        if not s.isValid() or len(p.solids().vals()) != 1:
            print("invalid or multi-solid:", k)
    names = list(d)
    for i, a in enumerate(names):
        for b in names[i+1:]:
            v = d[a].val().intersect(d[b].val()).Volume()
            if v > 0.5:
                print("overlap", a, b, round(v, 1))
    print("gaps: spindle to bush top", round(d["drv_spindle"].val().distance(d["drv_bush_top"].val()), 3),
          "; wheel to body", round(d["drv_wheel"].val().distance(d["drv_body"].val()), 3),
          "; wheel to pinion", round(d["drv_wheel"].val().distance(d["drv_pinion"].val()), 3))
    mass = sum(p.val().Volume() for p in d.values())*7.85e-6
    print(f"driver {mass:.1f} kg (module envelope counted as steel)")
    for s in (0, FLOAT):
        d = driver(s)
        print("tip pushed up", s, "-> overlap spindle/wheel", round(d["drv_spindle"].val().intersect(d["drv_wheel"].val()).Volume(), 1),
              "; nut stub top z", round(d["drv_spindle"].val().BoundingBox().zmax, 1))

if __name__ == "__main__":
    check()
