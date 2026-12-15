from lib.features import *
# axis +x, tip at origin; tip fits the 6 mm spindle notch
tip_w, tip_l, body_d, body_l = 5.95, 8, 12, 30
def make(body_l=body_l, pin=None):
    p = (cyl(body_d, body_l, (tip_l, 0, 0), (1, 0, 0))
        .union(box(0, -tip_w/2, -4, tip_l, tip_w, 8))
        .cut(cyl(4.2, 10, (tip_l+body_l, 0, 0), (-1, 0, 0))))
    for s in (1, -1):                                                # 0.8 x 45 degree lead-in on both long edges of the tip (README step 60)
        p = p.cut(cq.Workplane("XY").polyline([(0, s*2.175), (0, s*2.98), (0.805, s*2.98)]).close().extrude(8).translate((0, 0, -4)))
    p = p.cut(cyl(13, 7.2, (25.2, 0, 0), (1, 0, 0)).cut(cyl(9, 7.2, (25.2, 0, 0), (1, 0, 0))))     # relief d9 x 7.2: the economiser brush (README step 64) loses contact here when the plunger is home
    return p.cut(cyl(4, 20, (pin, -10, 0), (0, 1, 0))) if pin else p
# long: with the armature disc of the coil, pinned (d4 cross hole) at x 59.8
variants = {"long": (71, 59.8)}
part = make()
