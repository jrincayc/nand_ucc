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

S, D, PIN = (-56.0, 6.0), (-12.0, -40.0), 29.0
PHI = 0.379                          # lever turn for one step (rad): pad travel 3.2 mm at x 9, pawl stroke 10.5 mm at the rim (see pawl_pose)
TIP0, TIPD = (10.55, 3.5), 11.11     # pawl tip from its rivet
RT = 19.0                                # radius on the radial face where the pawl pushes
def pawl_pose(stage):
    """Pin position, and pawl angle, so that the tip is on the radial face (r 17.6) at wheel angle 150 + 30 stage degrees."""
    f = PHI*stage
    pin = (S[0]+PIN*math.cos(f), S[1]-PIN*math.sin(f))
    ta = math.radians(150+30*stage)
    tip = (RT*math.cos(ta), RT*math.sin(ta))
    psi = math.degrees(math.atan2(tip[1]-pin[1], tip[0]-pin[0])-math.atan2(TIP0[1], TIP0[0]))
    return pin, psi

def local(pos=0, stage=0):
    """stage 0: at rest in position pos; stage 1: end of the drive stroke (wheel 30 degrees on, lever pulled in)."""
    out = {}
    out["sel_plate"] = m("sel_plate").part
    out["sel_shaft"] = m("sel_shaft").part
    ang = 30*(pos+stage)
    for k in range(LEVELS):
        out[f"sel_bank{k}"] = m("sel_bank").part.translate((0, 0, 6+4*k))
        out[f"sel_sleeve{k}"] = m("sel_sleeve").part.translate((0, 0, 8+4*k))
        out[f"sel_wiper{k}"] = m("sel_wiper").part.rotate(O, (0, 0, 1), ang).translate((0, 0, 9+4*k))
        for g in (30, 60, 90, 120, 150):                       # brass contact screws M3, heads touch the wiper plane
            out[f"sel_contact{k}_{g}"] = cylz(3, 3, (20*math.cos(math.radians(g)), 20*math.sin(math.radians(g)), 6+4*k))
    out["sel_wheel"] = m("sel_wheel").part.rotate(O, (0, 0, 1), ang).translate((0, 0, 24))
    for i, g in enumerate((90, 210, 330)):
        out[f"sel_post{i}"] = m("sel_post").part.translate((25*math.cos(math.radians(g)), 25*math.sin(math.radians(g)), 6))
    # step magnet: yoke, coil envelope (OD 20, ID 8; 500 turns of d0.36 in 10 layers of 54, README step 67), lever on its post, drive pawl riveted to the lever, detent pawl on its post
    out["sel_magnet"] = m("sel_magnet").part.translate((-47, -1.8, 6))
    out["sel_core"] = m("sel_core").part.rotate(O, (1, 0, 0), -90).translate((-47, -34.8, 26))
    out["sel_coil"] = cylz(20, 22, (0, 0, 0)).cut(cylz(8, 22, (0, 0, 0))).rotate(O, (1, 0, 0), -90).translate((-47, -28.8, 26))
    pv = m("sel_pivot")
    out["sel_lever_post"] = pv.make(*pv.variants["post"]).translate((*S, 6))
    out["sel_detent_post"] = pv.make(*pv.variants["post"]).translate((*D, 6))
    out["sel_lever"] = m("sel_lever").part.rotate(O, (0, 0, 1), -math.degrees(PHI*stage)).translate((*S, 24))
    pin, psi = pawl_pose(stage)
    out["sel_rivet"] = pv.make(*pv.variants["rivet"]).translate((*pin, 24))
    out["sel_pawl"] = m("sel_pawl").part.rotate(O, (0, 0, 1), psi).translate((*pin, 24))
    out["sel_detent"] = m("sel_detent").part.translate((*D, 24))
    for k, q, z in (("lever", (-64, -20), 24), ("pawl", (-30, 28), 24), ("detent", (-30, -20), 24)):
        out["sel_pin_"+k] = pv.make(*pv.variants["pinhi" if k == "pawl" else "pin"]).translate((*q, 6))
    sp = m("sel_spring")
    def spring(name, a, b, z):
        v = (b[0]-a[0], b[1]-a[1]); L = math.hypot(*v); n = L-4
        ang = math.degrees(math.atan2(v[1], v[0]))
        out[name] = sp.make(n).translate((0, 0, 0)).rotate(O, (0, 0, 1), ang).translate((a[0]+v[0]/L*2, a[1]+v[1]/L*2, z))
    f = PHI*stage
    c, s_ = math.cos(f), -math.sin(f)
    lt = (-5.5, -3.5)                                                       # lever hole, rotated by -f (clockwise)
    ltg = (S[0]+lt[0]*math.cos(f)+lt[1]*math.sin(f), S[1]-lt[0]*math.sin(f)+lt[1]*math.cos(f))
    spring("sel_spring_lever", ltg, (-64, -20), 29.8)
    a = math.radians(psi)
    ph = (-3.5, -2)
    phg = (pin[0]+ph[0]*math.cos(a)-ph[1]*math.sin(a), pin[1]+ph[0]*math.sin(a)+ph[1]*math.cos(a))
    spring("sel_spring_pawl", phg, (-30, 28), 33.8)
    dh = (4, 8)
    dhg = (D[0]+dh[0], D[1]+dh[1])
    spring("sel_spring_detent", dhg, (-30, -20), 29.8)
    return out

def items(zc, pos=0, stage=0):
    out = {}
    for k, p in local(pos, stage).items():
        out[k] = p.rotate(O, Y, -90).translate((TX, TY, zc+ZOFF))
    return out

if __name__ == "__main__":
    it = items(-330)
    print("invalid:", [k for k, v in it.items() if not v.val().isValid()])
    b = [min(v.val().BoundingBox().xmin for v in it.values()), max(v.val().BoundingBox().xmax for v in it.values())]
    print("x range", [round(t, 1) for t in b])
