# Turntable brake release (README step 75): detent magnet family with a wedge plunger, in the turndrive frame. python brake_release.py  -> clash and clearance checks.
import importlib, math
import cadquery as cq
m = lambda n: importlib.import_module("parts."+n)
O, X, Z = (0, 0, 0), (1, 0, 0), (0, 0, 1)
AX, ZA, YT = 127.5, 108.0, -31.0         # plunger axis x, height, and y offset (head x -> world y = -x - 31: wedge end at y -47 when released)
def put(p):
    """detent head frame (axis along x at y 0, z 16) to the brake frame: bolting face of the bracket down."""
    return p.translate((0, 0, -16)).rotate(O, X, 180).rotate(O, Z, -90).translate((AX, YT, ZA))
def items(released=True):
    br = m("detent_bracket")
    stroke = 0 if released else 8                          # braked: plunger 8 mm out (head +x), wedge away from the ears
    out = {"b_bracket": put(br.make(*br.variants["wide"])), "b_stand": m("brk_stand").part,
           "b_cup": put(m("detent_cup").part.rotate(O, (0, 1, 0), 90).translate((86, 0, 16))),
           "b_coil": put(m("detent_coil").part.rotate(O, (0, 1, 0), 90).translate((86+11, 0, 16))),
           "b_disc": put(m("detent_disc").part.rotate(O, (0, 1, 0), 90).translate((86+11+stroke, 0, 16))),
           "b_spring": put(m("detent_spring").part.rotate(O, (0, 1, 0), 90).translate((86+7+stroke, 0, 16))),
           "b_plunger": put(m("brk_plunger").part.translate((16+stroke, 0, 16)))}
    for k in ("det_sleeve", "det_brush", "det_bspring", "det_bcap"):
        out["b_"+k] = put(m(k).part)
    return out

def world():
    """the parts the release sits next to, in the turndrive frame"""
    import turndrive
    w = dict(turndrive.drive())
    w.update({"table": m("turn_rim").part.translate((0, 0, 61.5)), "disc": m("turn_table").part.translate((0, 0, 61.5)),
              "deck": m("turn_deck").part.translate((0, 0, 40)), "base": m("arm_base").part,
              "drum": m("col_drum").part.translate((0, 0, 91.5)), "ring": m("turn_ring").part.translate((0, 0, 58.5))})
    return w

if __name__ == "__main__":
    world = world()
    t = world["table"]
    for rel in (True, False):
        it = items(rel); print("released (wedge in the ears)" if rel else "braked (wedge out)")
        for k, p in it.items():
            for w, q in world.items():
                v = p.val().intersect(q.val()).Volume()
                if v > 0.5: print("  overlap", k, w, round(v, 1))
        for a in ("b_plunger", "b_cup", "b_bracket", "b_stand"):
            print("  gap", a, "to band", round(it[a].val().distance(world["tt_band"].val()), 2), "to table rim", round(it[a].val().distance(world["table"].val()), 2),
                  "to post", round(it[a].val().distance(world["tt_bpost"].val()), 2), "to frame", round(it[a].val().distance(world["tt_frame"].val()), 2))
    it = items(True)
    b = it["b_plunger"].val().BoundingBox(); print("wedge box released", [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)])
    mass = sum(p.val().Volume() for k, p in it.items() if k in ("b_stand", "b_bracket", "b_plunger"))*7.85e-6
    print(f"stand + bracket + plunger {mass:.1f} kg")
