# 90 degree vee: bars d8 to d95 and discs to d230. x width, y height, z thickness.
from lib.features import *

w, h, t, base, half = 180, 100, 20, 15, 85
part = (box(-w/2, 0, 0, w, h, t)
        .cut(cq.Workplane().polyline([(0, base), (half, base+half), (-half, base+half)]).close().extrude(t))
        .cut(box(-2, base-3, 0, 4, 6, t)))                     # relief at the root
for x in (-70, 70):
    part = part.cut(cyl(6.75, 14, (x, 0, t/2), (0, 1, 0)))     # M8
