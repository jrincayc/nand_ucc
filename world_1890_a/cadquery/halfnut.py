# Half-nut drive: module at the tail end turns a d8 rod along the bed (x 28.095, y -173.1); a pinion on the rod,
# held by a carrier on the apron, turns the cam (46 teeth) 60 degrees. Checks fit at both ends and both cam states.
import importlib, math
import cadquery as cq
import lathe, gearbox
from modenv import mod_box
m = lambda n: importlib.import_module("parts."+n)
O, Z = (0, 0, 0), (0, 0, 1)
PX, PY = 28.095, -153.1                  # rod axis before the centre-height shift (cam axis is (0, -140))
ROD_Z, MOD_FACE = -802, -828

def items(zc=-330, nut_open=False):
    out = {}
    H = lathe.H
    sweep = m("half_nut_cam").sweep
    out["hn_coupling"] = m("hn_coupling").part.translate((PX, PY-H, -820))
    out["hn_module"] = mod_box((PX, PY-H, MOD_FACE), "+z")
    cam_turn = -sweep if nut_open else 0
    p = (0, 0); q = (PX, PY+140)
    turn = gearbox.mesh_turn(cam_turn, 46, 16, p, q)
    out["hn_rod"] = m("hn_rod").part.rotate(O, Z, turn).translate((PX, PY-H, ROD_Z))     # the rod's flat follows the pinion's D bore: the controller turns the rod to the phase of the mesh
    out["hn_pinion"] = m("hn_pinion").part.rotate(O, Z, turn).translate((PX, PY-H, zc+30))
    out["hn_carrier"] = m("hn_carrier").part.translate((0, -H, zc))
    return out

if __name__ == "__main__":
    print("invalid:", [k for k, v in items().items() if not v.val().isValid() or len(v.solids().vals()) != 1])
    seen = {(a, b) for a, b, v in lathe.overlaps(lathe.items())}
    for zc in (-158, -330, -620):
        for op in (False, True):
            full = lathe.items(zc, 0, op)
            hn = items(zc, op)
            full.update(hn)
            print(f"zc={zc} open={op}:", [o for o in lathe.overlaps(full, set(hn)) if o[:2] not in seen])
    for tip, ext, zc, c in ((-480, 168.14, -570, 10), (-268, 205, -318, 0)):
        full = lathe.items(zc, c); full.update(lathe.tailstock(tip, ext)); hn = items(zc)
        full.update(hn)
        print("tailstock", tip, [o for o in lathe.overlaps(full, set(hn))])
    full = lathe.items(-330, 0); full.update(lathe.steady(-312, 95)); hn = items(-330); full.update(hn)
    print("steady", [o for o in lathe.overlaps(full, set(hn))])
