# Headstock and chuck in spindle coordinates (z along the axis, nose at z=0, y up).
import importlib, math, itertools, sys
import cadquery as cq
m = lambda n: importlib.import_module("parts."+n)
O, X, Y, Z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)

def items(r_pin):
    ring = m("cam_ring")
    c = (r_pin**2-ring.e**2-ring.R**2)/(2*ring.e*ring.R)
    x, y = ring.pt(math.degrees(math.acos(c)))
    turn = 90-math.degrees(math.atan2(y, x))
    def chuck(p):                       # chuck frame to spindle frame
        return p.rotate(O, Y, 180).translate((0, 0, 8))
    out = {"spindle": m("spindle").part, "base": m("headstock_base").part,
           "pulley": m("drive_pulley").part.translate((0, 0, 124))}
    for v, z, zb, flip in (("front", 29, 24, False), ("rear", 215, 263, True)):
        L = m("bearing_block").variants[v]
        out[v+"_block"] = m("bearing_block").make(L).translate((0, 0, z))
        out[v+"_cap"] = m("bearing_cap").make(L).translate((0, 0, z))
        b = m("bush_half").make(*m("bush_half").variants[v])
        if flip:
            b = b.rotate(O, X, 180).mirror("XZ")
        b = b.translate((0, 0, zb))
        out[v+"_bush_up"] = b
        out[v+"_bush_lo"] = b.mirror("XZ")
    for i in (0, 1):
        out[f"nut{i}"] = m("preload_nut").part.translate((0, 0, 263+8*i))
    br, pl = m("detent_bracket"), m("detent_plunger")
    out["bracket"] = br.make(*br.variants["wide"])
    out["plunger"] = pl.make(*pl.variants["long"]).translate((41.2, 0, 16))        # engaged in the spindle notch
    R = lambda p, x: p.rotate(O, Y, 90).translate((x, 0, 16))                      # local z -> +x, shifted to x
    out["detent_cup"] = R(m("detent_cup").part, 86)
    out["detent_coil"] = R(m("detent_coil").part, 86+11)
    out["detent_disc"] = R(m("detent_disc").part, 86+11)                           # engaged: against the pole face
    out["detent_spring"] = R(m("detent_spring").part, 86+7)
    for k in ("det_sleeve", "det_brush", "det_bspring", "det_bcap", "ec_rod", "ec_base", "ec_leaf", "ec_post", "ec_yoke", "ec_coil", "ec_chute"):                # economiser brush on the bracket's +y side (README step 64)
        out[k] = m(k).part
    out["ec_chute_hi"] = m("ec_chute").make(*m("ec_chute").variants["hi"])
    out["ec_button_leaf"] = m("ec_button").part                                        # carbon buttons, step 99
    out["ec_button_post"] = m("ec_button").make(*m("ec_button").variants["post"])
    out["back_plate"] = chuck(m("chuck_back_plate").part)
    out["ring"] = chuck(ring.part.rotate(O, Z, turn).translate((0, 0, 18)))
    out["body"] = chuck(m("chuck_body").part)
    for i, a in enumerate((90, 210, 330)):
        jaw = m("chuck_jaw")
        out[f"jaw{i}"] = chuck(jaw.part.translate((r_pin-jaw.pin_x, 0, 0)).rotate(O, Z, a))
        out[f"pin{i}"] = chuck(m("jaw_pin").part.translate((r_pin, 0, 24.3)).rotate(O, Z, a))
    out["worm"] = chuck(m("chuck_worm").part.translate((0, 0, -29)).rotate(O, Y, 90).translate((0, 68, 25)))
    for i, x0 in enumerate((-28.2, 15.2)):
        out[f"wbush{i}"] = chuck(m("worm_bush").part.rotate(O, Y, 90).translate((x0, 68, 25)))
    return out, turn

if __name__ == "__main__":
    for r_pin in (26, 38, 50):
        out, turn = items(r_pin)
        shapes = {k: v.val() for k, v in out.items()}
        bad = [k for k, v in out.items() if not v.val().isValid() or len(v.solids().vals()) != 1]
        print(f"pin radius {r_pin}: ring turned {turn:.1f} deg, invalid/multi-solid: {bad}")
        for (a, s), (b, t) in itertools.combinations(shapes.items(), 2):
            A, B = s.BoundingBox(), t.BoundingBox()
            if (A.xmin > B.xmax or B.xmin > A.xmax or A.ymin > B.ymax or B.ymin > A.ymax
                    or A.zmin > B.zmax or B.zmin > A.zmax):
                continue
            v = s.intersect(t).Volume()
            if v > 0.5:
                print(f"  overlap {a} / {b}: {v:.1f} mm3")
        rot = [shapes[k] for k in shapes if k.startswith(("jaw", "body", "back"))]
        print("  max radius of chuck %.1f" % max(math.hypot(p.X, p.Y) for s in rot for p in s.Vertices()))
