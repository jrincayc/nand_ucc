# Steady rest frame: three radial pad slots on the +z face.
from lib.features import *

import math
part = box(-110, -96, -30, 220, 221, 20).cut(cyl(110, 20, (0, 0, -30)))
for a in (90, 210, 330):
    part = part.cut(box(50, -6.01, -22, 130, 12.02, 12).rotate((0, 0, 0), (0, 0, 1), a))
    for r in (92, 108):                                          # cap screws M5
        for s in (-10, 10):
            x, y = (r*math.cos(math.radians(a))-s*math.sin(math.radians(a)),
                    r*math.sin(math.radians(a))+s*math.cos(math.radians(a)))
            part = part.cut(cyl(4.2, 10, (x, y, -10), (0, 0, -1)))
for x in (-15, 15):
    part = part.cut(cyl(6.75, 18, (x, -96, -20), (0, 1, 0)))
for x in (-75, 75):                                              # M16 lift studs
    part = part.cut(cyl(14, 36, (x, 125, -20), (0, -1, 0)))
