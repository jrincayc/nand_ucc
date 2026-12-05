# Cradle base. z=0 underside. Sits on cone (hole), cone (slot) and flat.
from lib.features import *

width, t, hole = 200, 12, 16
def make(length, za, zv):
    """za: half spacing of the seats; zv: half spacing of the vee blocks."""
    p = box(-width/2, -length/2, 0, width, length, t).cut(cyl(hole, t, (-60, -za, 0)))
    p = p.cut(box(-60-hole/2, za-3, 0, hole, 6, t))            # slot, ends round
    for y in (za-3, za+3):
        p = p.cut(cyl(hole, t, (-60, y, 0)))
    for x in (-70, 70):
        for y in (-zv, zv):
            p = p.cut(cyl(8.5, t, (x, y, 0))).cut(cyl(14, 8.5, (x, y, 0)))
    return p
variants = {"long": (340, 150, 120), "short": (140, 50, 20)}
part = make(*variants["long"])
