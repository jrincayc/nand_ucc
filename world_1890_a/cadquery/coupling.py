# Tool changer: wrist half (hub, cover, slide, screw) latched on the tool half (cones, flat and stud on the gripper body top).
# Placed in the gripper frame: gripper body bottom z=0, top z=40, gripper centre x=y=0.
import importlib
import cadquery as cq
m = lambda n: importlib.import_module("parts."+n)
TOP = 40
def rot(p, a=90):
    return p.rotate((0, 0, 0), (0, 0, 1), a)

def tool_half():
    cone, pad, stud = m("seat_cone"), m("seat_pad"), m("pull_stud")
    out = {"cone0": cone.make(*cone.variants["dock"]).translate((-80, -50, TOP)),
           "cone1": cone.make(*cone.variants["dock"]).translate((80, -50, TOP)),
           "pad": pad.make(*pad.variants["tool"]).translate((0, 50, TOP)),
           "stud": stud.make(*stud.variants["tool"]).translate((0, 0, TOP))}
    for i, y in enumerate((-51, -38, 38, 51)):
        out[f"post{i}"] = m("cpl_post").part.translate((-125, y, -6))
        out[f"post_ins{i}"] = m("ins_bush").make(*m("ins_bush").variants["post"]).translate((-125, y, 0))
    return out

def wrist_half(shift=0):
    z0 = m("seat_pad").make(*m("seat_pad").variants["tool"]).val().BoundingBox().zmax + TOP
    out = {"cpl_hub": m("cpl_hub").part.translate((0, 0, z0)),
           "cpl_slide": m("latch_slide").part.translate((0, shift, z0+22)),
           "cpl_screw": m("latch_screw").part.translate((0, 0, z0+31)),
           "cpl_cover": m("cpl_cover").part.translate((0, 0, z0+40))}
    for i, x in enumerate((-51, -38, 38, 51)):
        out[f"pin{i}"] = m("cpl_pin").part.translate((x, 125, z0-4))
        out[f"pin_ins{i}"] = m("ins_bush").part.translate((x, 125, z0))
    import modules
    for k, p in modules.hub_module().items():
        out["cpl_"+k] = p.translate((0, 0, z0))
    return {k: rot(p) for k, p in out.items()}, z0

if __name__ == "__main__":
    t = tool_half(); w, z0 = wrist_half()
    t0 = m("grip_body").part
    print("seating face z", z0, "; cover top", z0+60)
    for k, p in t.items():
        print(k, "valid", p.val().isValid())
    print("gaps hub to cone0, cone1, pad:", [round(w["cpl_hub"].val().distance(t[k].val()), 3) for k in ("cone0", "cone1", "pad")])
    for sh in (0, -12, -25):
        w, z0 = wrist_half(sh)
        ov = [(a, b, round(w[a].val().intersect(p.val()).Volume(), 1)) for a in w for b, p in list(t.items())+[("body", t0)]
              if w[a].val().intersect(p.val()).Volume() > 0.5]
        ws = list(w.values())
        for i, a in enumerate(w):
            for b in list(w)[i+1:]:
                v = w[a].val().intersect(w[b].val()).Volume()
                if v > 0.5: ov.append((a, b, round(v, 1)))
        print("latch shift", sh, "overlaps", ov, "; stud head to slide", round(t["stud"].val().distance(w["cpl_slide"].val()), 3))
    mass = sum(p.val().Volume() for p in w.values())*7.85e-6
    print(f"wrist half {mass:.1f} kg")
