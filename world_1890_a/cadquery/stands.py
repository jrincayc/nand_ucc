# Tool stands: a plate on the bench with two cone posts and two pad posts under each tool; the tool rests with its body bottom
# (z=0 in the tool frame) on the cones and pads. A rack of six stands is placed around the dock (stations.DOCK) on an arc.
import importlib, math
import cadquery as cq
import coupling, gripper, driver, keyturn, stations, brush_tool
m = lambda n: importlib.import_module("parts."+n)
CONE_H = 23.46                                   # cone and pad contact above the post top (seat_pad.make height)

# name: (plate variant, cone post variant, pad post variant, pad x, pad z (tool frame))
STANDS = {"gripper_bar": ("grip", "gripper_bar", "gripper_bar", 100, 0),
          "gripper_disc": ("grip", "gripper_disc", "gripper_disc", 100, 0),
          "spreader_tail": ("grip", "spreader_tail", "spreader_tail", 100, 0),
          "spreader_steady": ("grip", "spreader_steady", "spreader_steady", 100, 0),
          "driver": ("drv", "driver_cone", "driver_pad", 150, -30),
          "key": ("key", "key", "key", 80, 0),
          "brush": ("key", "brush", "brush", 80, 0)}

def tool(name):
    """the tool as parked: jaws open, in the tool frame (body bottom z=0)."""
    out = {"tool_"+k: p for k, p in coupling.tool_half().items()}
    if name == "gripper_bar": g = gripper.gripper(0, 33, "barpad", 39)      # README step 119: bar pad jaws (the cradle hook jaws "bar" are retired)
    elif name == "gripper_disc": g = gripper.gripper(0, 33, "disc", 100)
    elif name == "spreader_tail": g = gripper.gripper(0, 30, "fork_tail", 55+11+30-1)
    elif name == "spreader_steady": g = gripper.gripper(0, 30, "fork_steady", 75+11+30-1)
    elif name == "driver": g = driver.driver()
    elif name == "brush": g = brush_tool.brush()
    else: g = keyturn.keyturner()
    out.update(g)
    return out

def stand(name):
    pv, cv, qv, xp, zp = STANDS[name]
    plate, post = m("stand_plate"), m("stand_post")
    lc = post.variants[cv][0]
    zt = -CONE_H-lc                                  # plate top
    out = {"stand_plate": plate.make(*plate.variants[pv]).translate((0, 0, zt))}
    cone, pad = m("seat_cone"), m("seat_pad")
    for i, y in enumerate((-50, 50)):
        out[f"stand_cone_post{i}"] = post.make(*post.variants[cv]).translate((-60, y, zt))
        out[f"stand_cone{i}"] = cone.part.translate((-60, y, -CONE_H))
        lq = post.variants[qv][0]
        out[f"stand_pad_post{i}"] = post.make(*post.variants[qv]).translate((xp, y, zt))
        out[f"stand_pad{i}"] = pad.part.translate((xp, y, zp-CONE_H))
    return out

def check(name):
    t, s = tool(name), stand(name)
    for k, p in s.items():
        if not p.val().isValid() or len(p.solids().vals()) != 1:
            print("invalid", k)
    bad = []
    for a, pa in t.items():
        for b, pb in s.items():
            v = pa.val().intersect(pb.val()).Volume()
            if v > 0.5: bad.append((a, b, round(v, 1)))
    gaps = [round(t["tool_cone0"].val().distance(s[k].val()), 2) for k in ("stand_cone0",)]
    body = t.get("grip_body") or t.get("drv_body") or t.get("key_body") or t.get("brush_body")
    print(f"{name}: overlaps {bad}; body to cone0 {body.val().distance(s['stand_cone0'].val()):.3f}, to pad0 {body.val().distance(s['stand_pad0'].val()):.3f}; plate top z {stand_zt(name):.1f}")

def stand_zt(name):
    return -CONE_H-m("stand_post").variants[STANDS[name][1]][0]

ARC = {"gripper_bar": -50, "gripper_disc": -30, "spreader_tail": -10, "spreader_steady": 10, "driver": 30, "key": 50, "brush": 70}
R_RACK = 720
RR = {"gripper_bar": 800, "key": 900, "brush": 900}      # the outer stands lie further out so that they clear the right-hand rail and its hooks (section 22)
rad = lambda name: RR.get(name, R_RACK)

def rack():
    """all stands with their tools in the lathe frame; tool body +x points radially outward from the dock."""
    out = {}
    for name, phi in ARC.items():
        a = math.radians(phi)
        xd, yd = rad(name)*math.cos(a), rad(name)*math.sin(a)
        parts = {**tool(name), **stand(name)}
        zt = stand_zt(name)
        for k, p in parts.items():
            q = p.translate((0, 0, -zt+stations.BENCH+0)) if False else p.translate((0, 0, -zt))
            q = q.rotate((0, 0, 0), (0, 0, 1), phi).translate((xd, yd, 0))
            out[f"{name}.{k}"] = stations.to_lathe(q, stations.DOCK[0], stations.BENCH+12, stations.DOCK[1])
    return out

if __name__ == "__main__":
    for n in STANDS:
        check(n)
