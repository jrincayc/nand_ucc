# Shifters: fork, screw, guide rod, module bracket with posts, and module envelope for the three sliding clusters.
import importlib, math
import cadquery as cq
from modenv import mod_box
m = lambda n: importlib.import_module("parts."+n)
# per shifter: cluster axis, screw, guide, rod/screw tip z, module face z, post positions, fork variant, bracket mirror, groove centre z above the cluster origin
def spec(tag):
    from parts import gearbox_plate as gp, drive_plate as dp
    if tag in "ab":
        ax = gp.S2 if tag == "a" else gp.S3
        return dict(ax=ax, P=gp.SCREW[tag], G=gp.GUIDE[tag], tip=302, face=536, posts=gp.POSTS[tag], pz=506, pl=22, post="post_ab",
                    rod="ab", fork=tag, mirror=(tag == "b"), gz=76 if tag == "a" else 34, br="a", dist=0)
    return dict(ax=dp.J, P=dp.SCREW, G=dp.GUIDE, tip=204, face=410, posts=dp.POSTS, pz=342, pl=60, post="post_s", rod="s", fork="s", mirror=False,
                gz=50, br="s")

HOME = {"a": 314, "b": 430, "s": 220}      # cluster origin at position 0, where the home contact closes

def items(tag, zorigin):
    """tag 'a', 'b' or 's'; zorigin: lathe z of the cluster's origin in its current position."""
    s = spec(tag)
    out = {}
    ax, P, G = s["ax"], s["P"], s["G"]
    fk = m("shift_fork")
    ang = math.degrees(math.atan2(P[1]-ax[1], P[0]-ax[0]))
    fv = fk.variants[s["fork"]]
    out[f"sh_{tag}_fork"] = fk.make(round(math.dist(ax, P), 3), *fv[1:]).rotate((0, 0, 0), (0, 0, 1), ang).translate((*ax, zorigin+s["gz"]))
    sc, rd = m("shift_screw"), m("shift_rod")
    out[f"sh_{tag}_screw"] = sc.make(*sc.variants["s" if tag == "s" else "ab"]).translate((*P, s["tip"]))
    out[f"sh_{tag}_rod"] = rd.make(*rd.variants[s["rod"]]).translate((*G, s["tip"]))
    br = m("shift_bracket").make(35)
    if s["mirror"]:
        br = br.mirror("YZ")
    out[f"sh_{tag}_bracket"] = br.translate((*P, s["face"]-8))
    sp = m("gearbox_spacer")
    for i, q in enumerate(s["posts"]):
        out[f"sh_{tag}_post{i}"] = sp.make(sp.variants[s["post"]]).translate((*q, s["pz"]))
    face = HOME[tag]+s["gz"]-12                       # -z face of the fork block at home
    c0 = face-22.5-0.2                                 # collar start; the leaf tab stands 0.2 off the block (0.3 of leaf deflection closes it)
    out[f"sh_{tag}_collar"] = m("limit_collar").part.translate((*G, c0))
    out[f"sh_{tag}_leaf"] = m("limit_leaf").part.translate((*G, c0))
    out[f"sh_{tag}_module"] = mod_box((*P, s["face"]), "-z")
    return out
