# Plunger of the turntable brake release (README step 75): the chuck detent plunger (d12 body, M5 tail tap, d4 cross pin hole for the armature disc) with a 25 mm longer reach:
# wedge tip 4.8 thick (local y) at the end, tapering at 10 degrees a flank over 3.4 mm to 6.0, 4.0 parallel, 11.2 tall with a 6 wide fork slot (z +-3, 17 long) over the ears' spring bolt; a flat stem 4.6 thick to local x 23.5, then d10 to x 33 where the d12 body starts (inside the bracket guide).
# Relief d9 x 7.2 at local x 50.4..57.6 for the economiser brush (the detent's relief shifted by the 25.2 mm reach). Axis +x, wedge end at the origin.
from lib.features import *
tip_l, flat_end, stem_end = 7.4, 23.5, 33
def make(body_l=71, pin=84.8):
    h = 5.6                                                      # wedge and flat stem 11.2 tall (the ears are 13.2)
    wedge = (cq.Workplane("XY").polyline([(0, -2.4), (3.4, -3.0), (tip_l, -3.0), (tip_l, 3.0), (3.4, 3.0), (0, 2.4)]).close().extrude(2*h).translate((0, 0, -h)))
    flat = box(tip_l-0.5, -2.3, -h, flat_end-tip_l+0.5, 4.6, 2*h)       # 4.6 thick: passes the ears' gap (5.4 clamped) up to y -70
    p = wedge.union(flat).union(cyl(10, stem_end-flat_end+0.5, (flat_end-0.5, 0, 0), (1, 0, 0))).union(cyl(12, body_l, (stem_end, 0, 0), (1, 0, 0)))
    p = p.cut(box(-1, -4, -3, 18, 8, 6))                         # fork slot 6 wide (z +-3) straddling the ears' spring bolt, 17 long from the tip
    p = p.cut(cyl(4.2, 10, (stem_end+body_l, 0, 0), (-1, 0, 0)))
    p = p.cut(cyl(13, 7.2, (50.4, 0, 0), (1, 0, 0)).cut(cyl(9, 7.2, (50.4, 0, 0), (1, 0, 0))))
    return p.cut(cyl(4, 20, (pin, -10, 0), (0, 1, 0)))
part = make()
