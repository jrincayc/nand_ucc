# Wrist head: disc under the pin flange; the tool plate (gripper) bolts underneath. z=0 on the underside.
from lib.features import *

r, g = 35*math.sqrt(0.5), 65*math.sqrt(0.5)
from lib.gear import spur
part = spur(2.5, 62, 30)                                        # ring gear m2.5, 62 teeth, tip circle 160 (roll drive)
for x in (-r, r):
    for y in (-r, r):
        part = part.cut(cyl(10.2, 20, (x, y, 10)))             # M12 up into the pin flange
for x in (-g, g):
    for y in (-g, g):
        part = part.cut(cyl(10.2, 20, (x, y, 0)))              # M12 for the tool plate
part = part.cut(cyl(10, 30, (0, 0, 0)))                       # wire hole from the tool coupling to the pin bore
part = part.cut(cyl(6, 5, (0, 65, 25)))                       # hole for the roll home pin (step 109): blind d6 x 5 from the top at r 65, angle 90
