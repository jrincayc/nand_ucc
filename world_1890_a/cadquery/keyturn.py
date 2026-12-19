# Chuck key turner: body, shaft with the drive key (reused), bushes and an envelope for the axis module behind it.
# Frame as the gripper (main block bottom z=0, top z=40, centre x=y=0). The key points along +x; tip at x=78, 48 beyond the block front (x=30).
import importlib, math
import cadquery as cq
from modenv import mod_box
m = lambda n: importlib.import_module("parts."+n)
TIP_X = 78               # key tip along the body x axis
ZA = -50                 # key axis height
FLOAT = 12

def keyturner(back=0):
    """back: how far the key has been pushed back (0..12)."""
    O = (0, 0, 0)
    b = m("col_bush"); b = (b, b.variants["key"])
    to = lambda p, x: p.rotate(O, (0, 0, 1), 90).rotate(O, (0, 1, 0), 90).translate((x, 0, ZA))
    out = {"key_body": m("key_body").part,
           "key_shaft": to(m("key_shaft").part, -90+30-30+0).translate((back*-1, 0, 0)) if False else to(m("key_shaft").part, 30-120-back),
           "key_key": to(m("drive_key").part.rotate(O, (1, 0, 0), 180).translate((0, 0, 72)), 30-24-back+0),
           "key_bush_rear": to(b[0].make(*b[1]), -60),
           "key_bush_front": to(b[0].make(*b[1]), 10),
           "key_bracket": m("key_bracket").part,      # README step 103: channel between the module and the block
           "key_module": mod_box((-90, 0, ZA), "+x")}   # axis module (MODULE.md), shaft toward +x into the key shaft coupling
    return out

def check():
    d = keyturner()
    for k, p in d.items():
        s = p.val()
        if not s.isValid() or len(p.solids().vals()) != 1:
            print("invalid or multi-solid:", k)
    names = list(d)
    for i, a in enumerate(names):
        for c in names[i+1:]:
            v = d[a].val().intersect(d[c].val()).Volume()
            if v > 0.5:
                print("overlap", a, c, round(v, 1))
    bb = lambda k: [round(v, 1) for v in (lambda x: (x.xmin, x.xmax, x.ymin, x.ymax, x.zmin, x.zmax))(d[k].val().BoundingBox())]
    print("shaft", bb("key_shaft"), "key", bb("key_key"))
    mass = sum(p.val().Volume() for p in d.values())*7.85e-6
    print(f"key turner {mass:.1f} kg (module envelope as steel)")

if __name__ == "__main__":
    check()
