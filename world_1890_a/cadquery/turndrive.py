# Turntable drive: pinion shaft frame on the arm base's +x spoke, pinion (m2.5, 18) meshing the table's ring gear (90), wheel (m1.5, 40)
# and the module pinion (16) driven by the axis module (envelope 100 x 80 x 80, ASSUMED). Frame z=0 = arm base underside; same as stations.arm_dock.
import importlib, math
import cadquery as cq
m = lambda n: importlib.import_module("parts."+n)
XS = 135                # pinion shaft x (centre distance 135 = (90+18)*2.5/2)
XM = 177                # module output shaft x (centre distance 42 = (40+16)*1.5/2)

def drive():
    g, b = m("gear_fixed"), m("col_bush")
    out = {"tt_frame": m("tt_frame").part,
           "tt_shaft": m("tt_shaft").part.translate((XS, 0, 44)),
           "tt_pinion": g.make(*g.variants["tt_pinion"]).rotate((0, 0, 0), (0, 0, 1), 10).translate((XS, 0, 61.5)),
           "tt_wheel": g.make(*g.variants["input"]).translate((XS, 0, 124)),
           "tt_mpinion": g.make(*g.variants["drv_pinion"]).rotate((0, 0, 0), (0, 0, 1), 11.25).translate((XM, 0, 124)),
           "tt_bush_low": b.make(*b.variants["tt_low"]).translate((XS, 0, 42)),
           "tt_bush_top": b.make(*b.variants["tt_top"]).translate((XS, 0, 150)),
           "tt_stub": cq.Workplane().add(cq.Solid.makeCylinder(5, 18, cq.Vector(XM, 0, 122))),     # output shaft of the axis module
           "tt_module": cq.Workplane().box(80, 100, 80, centered=False).translate((168, -50, 42))}   # envelope of the axis module, ASSUMED
    return out

def check(table=None):
    d = drive()
    t = m("turn_table").part.translate((0, 0, 61.5))
    d2 = dict(d); d2["table"] = t
    d2["deck"] = m("turn_deck").part.translate((0, 0, 40)); d2["base"] = m("arm_base").part
    d2["drum"] = m("col_drum").part.translate((0, 0, 91.5)); d2["ring"] = m("turn_ring").part.translate((0, 0, 58.5))
    for k, p in d.items():
        s = p.val()
        if not s.isValid() or len(p.solids().vals()) != 1:
            print("invalid or multi-solid:", k)
    names = list(d2)
    for i, a in enumerate(names):
        for c in names[i+1:]:
            if a in d and c in d and False: continue
            v = d2[a].val().intersect(d2[c].val()).Volume()
            if v > 0.5:
                print("overlap", a, c, round(v, 1))
    dist = lambda a, c: round(d2[a].val().distance(d2[c].val()), 3)
    print("gaps: ring gear to pinion", dist("table", "tt_pinion"), "; wheel to module pinion", dist("tt_wheel", "tt_mpinion"),
          "; frame to base", dist("tt_frame", "base"), "; frame to deck", dist("tt_frame", "deck"), "; frame to drum", dist("tt_frame", "drum"),
          "; bush low to shaft", dist("tt_bush_low", "tt_shaft"), "; module to pinion", dist("tt_module", "tt_pinion"), "; wheel to module", dist("tt_wheel", "tt_module"))
    mass = sum(p.val().Volume() for p in d.values())*7.85e-6
    print(f"turntable drive {mass:.1f} kg (module envelope as steel); frame {d['tt_frame'].val().Volume()*7.85e-6:.1f} kg")
    print("table extent", t.val().BoundingBox().xmax)

if __name__ == "__main__":
    check()
