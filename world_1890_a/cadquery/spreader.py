# Spreader beam: gripper body and screw with fork jaws, placed over the lift studs of the tailstock and the steady rest (lathe frame).
import importlib, math, sys
import cadquery as cq
import gripper, lathe
m = lambda n: importlib.import_module("parts."+n)
HEAD_TOP, NECK_TOP, GAP = 50, 40, 2          # stud head top and underside above the plate face; clearance body to head
LIP_T = 12                                    # lip thickness; lip bottom is 24 above the plate face
X0_OPEN = 30                                  # jaw travel

def spreader(pitch, xc, yb, zc, rot=0, s=0, var="fork_steady"):
    """beam over a stud pair of pitch `pitch` centred at lathe x = xc, body bottom at lathe y = yb; s = jaw opening beyond the stud."""
    x0 = pitch/2 + 11 + s
    g = gripper.gripper(0, 0, var, x0 - 1, rot)
    out = {}
    for k, p in g.items():
        out["sp_"+k] = p.rotate((0, 0, 0), (1, 0, 0), -90).translate((xc, yb, zc))
    return out

def studs(item):                              # head top and stud x of a stud pair in lathe frame
    return [item[k].val().BoundingBox() for k in item if "stud" in k]

def check(name, items, pitch, xc, plate_y, zc, rot=0, var="fork_steady"):
    drop = m("grip_jaw").variants[var][0]
    yb = plate_y + 24 + drop
    lathe_items = {k: v for k, v in items.items()}
    for s in (30, 15, 0):
        sp = spreader(pitch, xc, yb, zc, rot, s, var)
        ov = []
        for a, pa in sp.items():
            for b, pb in lathe_items.items():
                v = pa.val().intersect(pb.val()).Volume()
                if v > 0.5 and not (v < 1700 and ("stud" in b)):
                    ov.append((a, b, round(v, 1)))
        stud_d = min(sp["sp_jaw_p"].val().distance(lathe_items[k].val()) for k in lathe_items if "stud" in k)
        print(f"{name} body bottom y {yb}; rot {rot} s {s}: overlaps {ov}; nearest fork to stud {stud_d:.2f}")
    sp = spreader(pitch, xc, yb, zc, rot, 0, var)
    lipz = min(sp["sp_jaw_p"].val().BoundingBox().ymin, sp["sp_jaw_n"].val().BoundingBox().ymin)
    print(f"  fork lip y {lipz:.1f} ({lipz-plate_y:.1f} above the plate face); head underside {plate_y+NECK_TOP}; lip top {lipz+LIP_T:.1f}")
    mass = sum(p.val().Volume() for p in sp.values())*7.85e-6
    print(f"  spreader {mass:.1f} kg (with axis module envelope)")

if __name__ == "__main__":
    ts = lathe.tailstock(-458)               # parking of README 91: saddle -150, tailstock -458, steady -300
    it = lathe.items(-150, 0)
    base = {**it, **ts}
    st = lathe.steady(-300)
    base.update(st)
    tail_studs = [ts[k].val().BoundingBox() for k in ("stud0", "stud1")]
    print("tail studs bbox y", [round(b.ymin, 1) for b in tail_studs], [round(b.ymax, 1) for b in tail_studs], "x", [round((b.xmin+b.xmax)/2, 1) for b in tail_studs])
    ss = [st[k].val().BoundingBox() for k in ("sr_stud0", "sr_stud1")]
    print("steady studs bbox y", [round(b.ymin, 1) for b in ss], [round(b.ymax, 1) for b in ss], "x", [round((b.xmin+b.xmax)/2, 1) for b in ss])
    zt = (tail_studs[0].zmin+tail_studs[0].zmax)/2; zs = (ss[0].zmin+ss[0].zmax)/2
    print('stud z', zt, zs)
    for rot in (0, 180):
        check("tailstock", base, 110, -7, -96, zt, rot, "fork_tail")
        check("steady", base, 150, 0, 125, zs, rot)
