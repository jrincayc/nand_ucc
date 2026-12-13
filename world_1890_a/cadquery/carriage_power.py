# Conductor bars along the bed (-x side) and two sliding shoes on the saddle: 8 circuits (LATHE_ELECTRICAL.md section 4).
import importlib
import cadquery as cq
import lathe, selector
m = lambda n: importlib.import_module("parts."+n)
O, X, Y, Z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)
XF = -141.0                          # strip face x; bars stand 0.5 proud, shoe tips 2.5 clear of them
Y0 = {"B": -184.0, "A": -142.0}      # strips B (lower) and A, 42 wide
Z0, BENCH = -700.0, -240.0
FEET = (110, 380, 650)

def fixed():
    out = {}
    back = m("cb_back").part
    out["cb_back"] = back.translate((XF-18, BENCH, Z0-5))             # x -150..-140
    cs, cbar = m("cond_strip"), m("cond_bar")
    for s, y0 in Y0.items():
        out[f"cb_strip_{s}"] = cs.make(*cs.variants["column"]).rotate(O, Z, 90).translate((XF, y0, Z0))
        for k in range(4):
            out[f"cb_bar_{s}{k}"] = cbar.make(*cbar.variants["column"]).rotate(O, Z, 90).translate((XF, y0+7.5+9*k, Z0+5))
    foot = m("plate_foot").part
    for i, zf in enumerate(FEET):
        out[f"cb_foot{i}"] = foot.rotate(O, Y, -90).translate((XF-18, BENCH, Z0-5+zf))
    return out

def moving(zc):
    out = {}
    zsh = {"A": zc+80, "B": zc+48}
    h = m("cb_hanger").part
    out["cb_hanger"] = h.translate((-100, 0, zc+31))
    sh = m("brush_bar"); v = sh.variants["shoe_boom"]
    for s, y0 in Y0.items():
        out[f"cb_shoe_{s}"] = sh.make(*v).rotate(O, X, -90).translate((XF+3, y0-0.5, zsh[s]))
    out.update(selector.items(zc))
    return out

if __name__ == "__main__":
    fx = fixed()
    print("invalid:", [k for k, p in {**fx, **moving(-330)}.items() if not p.val().isValid() or len(p.solids().vals()) != 1])
    for k in ("cb_shoe_A", "cb_hanger", "cb_back", "cb_foot0"):
        b = {**fx, **moving(-330)}[k].val().BoundingBox()
        print(k, [round(t, 1) for t in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)])
    seen = {(a, b) for a, b, v in lathe.overlaps(lathe.items())}
    for zc in (-158, -330, -620):
        for c in (-60, 0, 70):
            full = lathe.items(zc, c)
            mv = {**fx, **moving(zc)}
            full.update(mv)
            print(f"zc={zc} c={c}:", [o for o in lathe.overlaps(full, set(mv)) if o[:2] not in seen])
    for tip, ext, zc, c in ((-480, 168.14, -570, 10),):
        full = lathe.items(zc, c); full.update(lathe.tailstock(tip, ext)); mv = {**fx, **moving(zc)}; full.update(mv)
        print("tailstock", [o for o in lathe.overlaps(full, set(mv))])
    full = lathe.items(-330, 0); full.update(lathe.steady(-312, 95)); mv = {**fx, **moving(-330)}; full.update(mv)
    print("steady", [o for o in lathe.overlaps(full, set(mv))])
    # gap shoe to bars
    full = {**fx, **moving(-330)}
    print("shoe A to bar A0:", round(full["cb_shoe_A"].val().distance(full["cb_bar_A0"].val()), 2), "shoe B to bar B3:", round(full["cb_shoe_B"].val().distance(full["cb_bar_B3"].val()), 2))
