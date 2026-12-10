# Wedge slide of the arm latch. Bottom z=0 (pocket floor), stud on y=0 when engaged, moves 25 along y.
import math
from lib.features import *

t = 7.8                                                        # head underside above the pocket floor
zr = t-74*math.tan(math.radians(3))                            # roof falls 3 degrees from y=-4 to y=70
part = (cq.Workplane("YZ").polyline([(-40, 0), (95, 0), (95, 17.8), (70, 17.8), (70, zr), (-4, t), (-40, t)])
        .close().extrude(30, both=True))
part = (part.cut(box(-11, 0, -1, 22, 25, 20)).cut(cyl(22, 20, (0, 0, -1)))
        .cut(cyl(36, 20, (0, 25, -1)))                         # keyhole: head passes at y=25
        .cut(cyl(12.1, 26, (0, 70, 9), (0, 1, 0))))            # Tr12x3 nut, thread per specification
