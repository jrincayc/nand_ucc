# Rail car and track in the dock frame (x_d across, y_d along the rails, z_d up from the dock plate top; bench at z_d = -150).
# The dock plate stands on three posts on the ties; two side frames carry the axles; one axle is driven by an axis module through a gear pair.
import importlib, math
import cadquery as cq
m = lambda n: importlib.import_module("parts."+n)
BENCH = -150
ZB = lambda z: BENCH+z          # z above the bench to z_d
YR = lambda p: p.rotate((0, 0, 0), (0, 1, 0), 90)      # part axis z -> x
YL = lambda p: p.rotate((0, 0, 0), (0, 1, 0), -90)     # part axis z -> -x
RZ = lambda p: p.rotate((0, 0, 0), (0, 0, 1), 180)
GAUGE = 390             # rail centres at x_d +-390
_ph = {}

def car(with_track=True):
    g, bu, hk = m("gear_fixed"), m("col_bush"), m("park_hook")
    out = {"car_frame_l": m("car_beam").part.translate((-320, 0, ZB(35))),
           "car_frame_r": RZ(m("car_beam").part).translate((320, 0, ZB(35)))}
    for i, y in enumerate((-208, 0, 208)):
        out[f"car_tie{i}"] = m("car_tie").part.translate((0, y, ZB(35)))
    for i, (x, y) in enumerate(((-120, -208), (-120, 208), (240, 0))):
        out[f"car_post{i}"] = m("car_post").part.translate((x, y, ZB(85)))
    for s, xb in (("l", -350), ("r", 290)):
        for j, y in enumerate((-290, 290)):
            out[f"car_bush_{s}{j}"] = YR(bu.make(*bu.variants["car"])).translate((xb, y, ZB(60)))
    for j, y in enumerate((-290, 290)):
        out[f"car_axle{j}"] = YR(m("car_axle").part).translate((-410, y, ZB(60)))
        out[f"car_wheel_r{j}"] = YR(m("car_wheel").part).translate((352, y, ZB(60)))
        out[f"car_wheel_l{j}"] = YL(m("car_wheel").part).translate((-352, y, ZB(60)))
    # drive: 48 teeth on the +y axle, 24 teeth on the module shaft, centre distance 72; module outside the end of the side frames
    big, small = g.make(*g.variants["d48"]), g.make(*g.variants["d24"])
    if "ph" not in _ph:
        a = YR(big).translate((96, 290, ZB(60)))
        for k in range(0, 360):
            b = YR(small.rotate((0, 0, 0), (0, 0, 1), k*0.5)).translate((96, 362, ZB(60)))
            if a.val().intersect(b.val()).Volume() < 0.5:
                _ph["ph"] = k*0.5
                break
    out["car_gear"] = YR(big).translate((96, 290, ZB(60)))
    out["car_pinion"] = YR(small.rotate((0, 0, 0), (0, 0, 1), _ph["ph"])).translate((96, 362, ZB(60)))
    out["car_stub"] = cq.Workplane().add(cq.Solid.makeCylinder(12.5, 24, cq.Vector(96, 362, ZB(60)), cq.Vector(1, 0, 0)))
    from modenv import mod_box
    out["car_module"] = mod_box((120, 362, ZB(60)), "-x")     # axis module 125 x 80 x 80
    out["car_mbracket"] = m("car_mbracket").part.translate((0, 0, ZB(60)))   # step 101: the module's L bracket on the right frame's end
    # track conductor under the middle tie, shoe on the tie
    import math as _m
    strip = m("cond_strip").make(*m("cond_strip").variants["track"]).rotate((0, 0, 0), (1, 0, 0), -90)
    out["car_strip"] = strip.translate((179, -540, ZB(8)))
    for k in range(4):
        bar = m("cond_bar").make(*m("cond_bar").variants["track"]).rotate((0, 0, 0), (1, 0, 0), -90)
        out[f"car_cbar{k}"] = bar.translate((179+7.5+9*k, -530, ZB(8)))
    sh = m("brush_bar")
    shoe = sh.make(*sh.variants["shoe_col"]).rotate((0, 0, 0), (0, 1, 0), -90)
    out["car_shoe"] = shoe.translate((221.5, 0, ZB(11)))
    # step 111: car wires, four conductors (P1, P2, E, S) from the four brush leads of the shoe (pitch 9, x 185.5..212.5, assumed) to the lower ends of the dock posts
    # (x 44|60, y +-14) over the middle tie, and the same four to the module's -y face (y 322); d1.0 with insulation, clipped to the car, no flexing.
    import wire_route
    xs_ = (185.5, 194.5, 203.5, 212.5); pp_ = ((44, -14), (44, 14), (60, -14), (60, 14))
    for i, (xi, (xp, yp)) in enumerate(zip(xs_, pp_)):
        yi, z = -24-3*i, -50-3*i                     # car frame: dock plate top z 0, middle tie top -65, shoe leads at z -120
        out[f"car_wire_post{i}"] = wire_route.tube([(xi, -15, -120), (xi, yi, -120), (xi, yi, z), (xp, yi, z), (xp, yp, z), (xp, yp, -36.9)])
        out[f"car_wire_mod{i}"] = wire_route.tube([(xi+2, 15, -127), (xi+2, 321, -127)])
    if with_track:
        for s, x in (("l", -GAUGE), ("r", GAUGE)):
            out[f"track_rail_{s}"] = m("car_rail").part.translate((x, 210, BENCH))        # y_d -540..960: ends before the spindle drive feet (lathe z 165)
        for j, y in enumerate((-290, 290)):
            out[f"track_hook_r{j}"] = (hk.make(True) if j == 0 else hk.part).translate((428, y, BENCH))
            if j == 0:                          # step 108: the dock-seated contact under the arm of the hook at y_d -290 (the wheel bows the leaf)
                tilt = lambda p: p.rotate((0, 0, 0), (1, 0, 0), 90)
                out["seat_fibre"] = tilt(m("trip_fibre").part).translate((428-42, y+15, BENCH+106))
                out["seat_leaf"] = tilt(m("trip_leaf").part).translate((428-42, y+15, BENCH+105.5))
            out[f"track_hook_l{j}"] = RZ(hk.part).translate((-428, y, BENCH))
        # end stops outside the rail ends (rails y_d -540..960); car side frames end 320 from the car centre, x +-290..350
        for s_, x in (("l", -350), ("r", 290)):
            cs = m("car_stop")
            ct = s_ == "r"                      # README step 106: the end contacts are on the right-hand stops
            out[f"track_stop_{s_}_back"] = (cs.make("back") if ct else cs.part).translate((x, -540, BENCH))
            out[f"track_stop_{s_}_front"] = (cs.make("front") if ct else cs.part).translate((x, 960, BENCH))
            if ct:
                out["trip_fibre_back"] = m("trip_fibre").part.translate((x+26, -540+38, BENCH+45))
                out["trip_leaf_back"] = m("trip_leaf").part.translate((x+26, -540+39.5, BENCH+45))
                out["trip_fibre_front"] = m("trip_fibre").part.translate((x+26, 960+0.5, BENCH+45))
                out["trip_leaf_front"] = m("trip_leaf").part.translate((x+26, 960, BENCH+45))
    return out

def check():
    import stations
    c = car()
    d = stations.dock()
    allp = dict(c)
    allp.update({"dock_"+k: v for k, v in d.items()})
    bad = []
    for k, p in c.items():
        s = p.val()
        if not s.isValid() or len(p.solids().vals()) != 1:
            bad.append(k)
    print("invalid or multi-solid:", bad)
    names = list(allp)
    ov = []
    for i, a in enumerate(names):
        A = allp[a].val().BoundingBox()
        for b in names[i+1:]:
            if a.startswith("dock_") and b.startswith("dock_"):
                continue
            B = allp[b].val().BoundingBox()
            if (A.xmin > B.xmax or B.xmin > A.xmax or A.ymin > B.ymax or B.ymin > A.ymax or A.zmin > B.zmax or B.zmin > A.zmax):
                continue
            v = allp[a].val().intersect(allp[b].val()).Volume()
            if v > 0.5:
                ov.append((a, b, round(v, 1)))
    print("overlaps:", ov)
    dist = lambda a, b: round(allp[a].val().distance(allp[b].val()), 3)
    print("gaps: frame to tie", dist("car_frame_l", "car_tie0"), dist("car_frame_r", "car_tie0"), "; post to tie", dist("car_post0", "car_tie0"), "; post to dock plate", dist("car_post0", "dock_plate"),
          "; wheel to rail", dist("car_wheel_r0", "track_rail_r"), dist("car_wheel_l1", "track_rail_l"), "; hook to wheel", dist("track_hook_r0", "car_wheel_r0"), dist("track_hook_l1", "car_wheel_l1"),
          "; gear to pinion", dist("car_gear", "car_pinion"), "; shoe to bar", dist("car_shoe", "car_cbar0"), "; flange to frame", dist("car_wheel_r0", "car_frame_r"))
    mass = sum(p.val().Volume() for k, p in c.items() if not k.startswith("track_"))*7.85e-6
    print(f"car {mass:.1f} kg (module envelope as steel); rails {sum(p.val().Volume() for k,p in c.items() if k.startswith('track_rail'))*7.85e-6:.1f} kg")

if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    check()
