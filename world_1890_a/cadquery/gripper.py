# Cradle gripper: placement and pick checks in the station plate frame (x across, y along, z up from the station face).
import importlib, math
import cadquery as cq
import stations
from modenv import mod_box
m = lambda n: importlib.import_module("parts."+n)
OPEN, CLOSED = 33, 0           # jaw leg inner face is at 101 + s from the centre

def gripper(zb, s=0, variant="bar", edge=100, rot=0):
    """gripper with its body bottom at height zb, jaws opened by s."""
    jaw = m("grip_jaw")
    j = jaw.make_rim() if variant == "rim" else jaw.make(*jaw.variants[variant])
    scr = m("grip_screw").part.rotate((0, 0, 0), (0, 1, 0), -90).translate((205, 0, 12.5))
    out = {"grip_body": m("grip_body").part, "grip_screw": scr,
           "grip_bracket": m("grip_bracket").part,         # README step 104
           "grip_module": mod_box((205, 0, 12.5), "-x"),   # axis module (MODULE.md), shaft on the end face at x 205
           "jaw_p": j.translate((edge+1+s, 0, 0)),
           "jaw_n": j.rotate((0, 0, 0), (0, 0, 1), 180).translate((-edge-1-s, 0, 0))}
    return {k: p.rotate((0, 0, 0), (0, 0, 1), rot).translate((0, 0, zb)) for k, p in out.items()}

def work(v="long", d=95):
    """a bar lying in the vees, axis y."""
    cr = m("cradle_plate"); up = m("seat_pad").make.__defaults__[1]
    zc = up + cr.t + 15 + d/2*math.sqrt(2)
    return cq.Workplane().add(cq.Solid.makeCylinder(d/2, 370 if v == "long" else 60, cq.Vector(0, -185 if v == "long" else -30, zc), cq.Vector(0, 1, 0)))

def check(v="long", variant="bar", d=95, edge=100, rot=0):
    st = stations.station(v)
    cr = m("cradle_plate"); up = m("seat_pad").make.__defaults__[1]
    top = up + cr.t                                     # cradle top
    under = up                                          # cradle underside
    wk = work(v, d)
    wtop = wk.val().BoundingBox().zmax
    drop = m("grip_jaw").variants[variant][0]
    zb = under - 2 - 12 + drop                          # lip top 2 mm under the cradle
    print(f"{v}/{variant}: work top {wtop:.1f} (above cradle top {wtop-top:.1f}); body bottom {zb:.1f}; lip bottom {zb-drop:.1f}; "
          f"station face to lip bottom {zb-drop:.1f}")
    clear = zb - wtop
    print(f"  body to work clearance {clear:.1f}")
    for s in (OPEN, 10, CLOSED):
        g = gripper(zb, s, variant, edge, rot)
        ov = []
        for gk, gp in g.items():
            for k, p in list(st.items())+[("work", wk)]:
                vol = gp.val().intersect(p.val()).Volume()
                if vol > 0.5: ov.append((gk, k, round(vol, 1)))
        dcr = min(g["jaw_p"].val().distance(st["cradle"].val()), g["jaw_n"].val().distance(st["cradle"].val()))
        print(f"  jaws {s:2d}: overlaps {ov}; lip to cradle {dcr:.2f}")
    # lifted by 15 with jaws closed: cradle, vees and work travel with the gripper
    g = gripper(zb+15, CLOSED, variant, edge, rot)
    moved = {k: st[k].translate((0, 0, 15)) for k in ("cradle", "vee0", "vee1")}
    ov = [(a, k) for a in ("jaw_p", "jaw_n") for k in ("plate", "cone0", "cone1", "pad") if g[a].val().intersect(st[k].val()).Volume() > 0.5]
    gap = min(g[a].val().distance(st[k].val()) for a in ("jaw_p", "jaw_n") for k in ("plate", "cone0", "cone1", "pad"))
    print(f"  lifted 15: jaw overlaps with station {ov}; jaw to station {gap:.2f}")
    mass = sum(p.val().Volume() for p in g.values())*7.85e-6
    print(f"  gripper {mass:.1f} kg; body bottom to cradle top {zb-top:.1f}")

if __name__ == "__main__":
    check("long", "bar", 95)
    check("short", "disc", 230, 70, 90)
    check("short", "bar", 95, 70, 90)


def check_rim(edge=100, pc=130):
    """rim grip of a d230 disc lying in the vees of the short station, axis y, jaws on the x sides; jaws closed at s=10."""
    st = stations.station("short")
    wk = work("short", 230)
    zc = wk.val().BoundingBox().zmax - 115
    zb = zc + pc                                        # body bottom: the pad centre pc under it, at the disc axis
    print(f"rim: disc axis {zc:.1f}, disc top {zc+115:.1f}, body bottom {zb:.1f}, clearance {zb-zc-115:.1f}")
    for s in (33, 20, 10):
        g = gripper(zb, s, "rim", edge)
        ov = [(gk, k, round(gp.val().intersect(p.val()).Volume(), 1)) for gk, gp in g.items()
              for k, p in list(st.items())+[("work", wk)] if gp.val().intersect(p.val()).Volume() > 0.5]
        print(f"  s={s}: overlaps {ov}")
    g = gripper(zb, 10, "rim", edge)
    for k in ("jaw_p", "jaw_n"):
        print(f"  {k}: to disc {g[k].val().distance(wk.val()):.2f}, to vee0/1 {g[k].val().distance(st['vee0'].val()):.2f}/{g[k].val().distance(st['vee1'].val()):.2f}")
