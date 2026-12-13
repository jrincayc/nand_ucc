# Carriage selector (stepping switch): ratchet wheel and four-level contact bank on a plate bolted to the saddle's -x face (README step 43).
# Local frame: shaft on z, plate z 0..6; mapped to the lathe with x_l -> +z, y_l -> +y, z_l -> -x.
import importlib, math
import cadquery as cq
m = lambda n: importlib.import_module("parts."+n)
O, Y = (0, 0, 0), (0, 1, 0)
TX, TY = -100.0, -150.0              # plate face on the saddle's -x face; shaft height (lathe y)
ZOFF = -20.0                         # shaft z relative to the saddle centre zc
LEVELS = 4
def cylz(d, l, p):
    return cq.Workplane().add(cq.Solid.makeCylinder(d/2, l, cq.Vector(*p), cq.Vector(0, 0, 1)))

def local(pos=0):
    out = {}
    out["sel_plate"] = m("sel_plate").part
    out["sel_shaft"] = m("sel_shaft").part
    for k in range(LEVELS):
        out[f"sel_bank{k}"] = m("sel_bank").part.translate((0, 0, 6+4*k))
        out[f"sel_sleeve{k}"] = m("sel_sleeve").part.translate((0, 0, 8+4*k))
        out[f"sel_wiper{k}"] = m("sel_wiper").part.rotate(O, (0, 0, 1), 30*pos).translate((0, 0, 9+4*k))
        for g in (30, 60, 90, 120, 150):                       # brass contact screws M3, heads touch the wiper plane
            out[f"sel_contact{k}_{g}"] = cylz(3, 3, (20*math.cos(math.radians(g)), 20*math.sin(math.radians(g)), 6+4*k))
    out["sel_wheel"] = m("sel_wheel").part.rotate(O, (0, 0, 1), 30*pos).translate((0, 0, 24))
    for i, g in enumerate((90, 210, 330)):
        out[f"sel_post{i}"] = m("sel_post").part.translate((25*math.cos(math.radians(g)), 25*math.sin(math.radians(g)), 6))
    # envelopes only: two electromagnets (28 x 40 x 22, bolted at the plate's M4 holes), return spring on the d6 stub
    out["sel_step_magnet"] = cq.Workplane().box(28, 40, 22, centered=False).translate((-66, -20, 6))
    out["sel_release_magnet"] = cq.Workplane().box(28, 40, 22, centered=False).translate((-66, -62, 6))
    out["sel_spring"] = cylz(12, 4, (0, 0, 28)).cut(cylz(6.1, 4, (0, 0, 28)))
    return out

def items(zc, pos=0):
    out = {}
    for k, p in local(pos).items():
        out[k] = p.rotate(O, Y, -90).translate((TX, TY, zc+ZOFF))
    return out

if __name__ == "__main__":
    it = items(-330)
    print("invalid:", [k for k, v in it.items() if not v.val().isValid()])
    b = [min(v.val().BoundingBox().xmin for v in it.values()), max(v.val().BoundingBox().xmax for v in it.values())]
    print("x range", [round(t, 1) for t in b])
