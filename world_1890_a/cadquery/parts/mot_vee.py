# V cradle for the main motor (frame d260): two 30 degree faces (120 degree V), apex 10 above the base.
# x across (340), y up (62), z along the motor axis (40). The motor axis sits 160 above the base.
from lib.features import *

part = box(-170, 0, 0, 340, 62, 40)
part = part.cut(cq.Workplane("XY").polyline([(-91.5, 62.83), (0, 10), (91.5, 62.83)]).close().extrude(40))
for x in (-120, 120):
    part = part.cut(cyl(13, 62, (x, 0, 20), (0, 1, 0)))        # to the sled, M12
for x in (-150, 150):
    part = part.cut(cyl(14, 30, (x, 32, 20), (0, 1, 0)))       # M16 tapped, clamp studs
