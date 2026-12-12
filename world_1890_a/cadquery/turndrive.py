# Turntable drive: a 4-start worm (od 35, root 24, lead 31.416) on the arm base's +x side drives the table's 90-tooth ring (module 2.5)
# at centre distance 127.5; the worm shaft (axis along y, at x 127.5, z 80) runs in two bronze-bushed blocks and is joined by a keyed
# sleeve to the axis module (125 x 80 x 80), which stands on a wing of the frame past the spoke edge, its shaft pointing -y.
# Frame z=0 = arm base underside; same as stations.arm_dock. The thread is not modelled: the worm is drawn as its root cylinder.
import importlib, math
import cadquery as cq
from modenv import mod_box
m = lambda n: importlib.import_module("parts."+n)
WX, WZ = 127.5, 80.0     # worm axis: x (centre distance 127.5 = 112.5 + 15) and height (table gear z 61.5..91.5, mid 76.5)
YF = 80.0                # module output face (the shaft protrudes to y 55)

def yaxis(p, y, x=WX, z=WZ):
    return p.rotate((0, 0, 0), (1, 0, 0), -90).translate((x, y, z))

def drive():
    b = m("col_bush")
    blk = m("tt_block").part
    out = {"tt_frame": m("tt_frame").part,
           "tt_worm": yaxis(m("tt_worm").part, -75),
           "tt_block_a": blk.translate((WX-15.5, -42, 40)).translate((0, 0, 0)),
           "tt_block_b": blk.translate((WX-15.5, 30, 40)),
           "tt_bush_a": yaxis(b.make(*b.variants["tt_top"]), -42),
           "tt_bush_b": yaxis(b.make(*b.variants["tt_top"]), 30),
           "tt_coupling": yaxis(m("tt_coupling").part, 44),
           "tt_drum": yaxis(m("tt_drum").part, -70),
           "tt_band": yaxis(m("tt_band").part, -70),
           "tt_bpost": m("tt_bpost").part.translate((WX-12.5, -72, 40)),
           "tt_stub": cq.Workplane().add(cq.Solid.makeCylinder(7.5, 25, cq.Vector(WX, 55, WZ), cq.Vector(0, 1, 0))),
           "tt_module": mod_box((WX, YF, WZ), "-y")}
    return out

def check(table=None):
    d = drive()
    t = m("turn_rim").part.translate((0, 0, 61.5))
    d2tab = m("turn_table").part.translate((0, 0, 61.5))
    d2 = dict(d); d2["table"] = t; d2["disc"] = d2tab
    d2["deck"] = m("turn_deck").part.translate((0, 0, 40)); d2["base"] = m("arm_base").part
    d2["drum"] = m("col_drum").part.translate((0, 0, 91.5)); d2["ring"] = m("turn_ring").part.translate((0, 0, 58.5))
    for k, p in d.items():
        s = p.val()
        if not s.isValid() or len(p.solids().vals()) != 1:
            print("invalid or multi-solid:", k)
    names = list(d2)
    for i, a in enumerate(names):
        for c in names[i+1:]:
            if a == "tt_block_a" and c == "tt_bush_a" or a == "tt_block_b" and c == "tt_bush_b":
                continue
            v = d2[a].val().intersect(d2[c].val()).Volume()
            if v > 0.5:
                print("overlap", a, c, round(v, 1))
    dist = lambda a, c: round(d2[a].val().distance(d2[c].val()), 3)
    print("gaps: worm to ring gear tips", dist("table", "tt_worm"), "; worm to block a, b", dist("tt_worm", "tt_block_a"), dist("tt_worm", "tt_block_b"),
          "; block a, b to table", dist("tt_block_a", "table"), dist("tt_block_b", "table"), "; to deck", dist("tt_block_a", "deck"), dist("tt_block_b", "deck"),
          "; frame to deck", dist("tt_frame", "deck"), "; frame to base", dist("tt_frame", "base"), "; frame to drum", dist("tt_frame", "drum"),
          "; module to table", dist("tt_module", "table"), "; module to drum", dist("tt_module", "drum"), "; module to deck", dist("tt_module", "deck"),
          "; drum to post", dist("tt_drum", "tt_bpost"), "; band to post", dist("tt_band", "tt_bpost"), "; band to drum", dist("tt_band", "tt_drum"), "; frame to post", dist("tt_frame", "tt_bpost"), "; coupling to module", dist("tt_coupling", "tt_module"), "; coupling to block b", dist("tt_coupling", "tt_block_b"))
    mass = sum(p.val().Volume() for p in d.values())*7.85e-6
    print(f"turntable drive {mass:.1f} kg (module envelope as steel); frame {d['tt_frame'].val().Volume()*7.85e-6:.1f} kg")

if __name__ == "__main__":
    check()
