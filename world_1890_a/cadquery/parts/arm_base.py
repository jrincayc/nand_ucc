# Arm half of the dock: seats on the two dock cones and the flat, latched down on the stud.
# Underside z=0 (seating face), top z=40; stud on the axis; slide pocket along y.
from lib.features import *

t = 40
seats = [(-150, -110), (-150, 110)]
part = box(-180, -140, 0, 360, 280, t)
for x, y in seats:
    part = part.cut(cyl(24, 20, (x, y, 0)))                    # cone seats (blind, from below)
part = part.cut(cyl(44, t, (0, 0, 0)))                         # stud bore
part = part.cut(box(-31.5, -70, 22, 63, 170, 18))              # slide pocket, floor z=22
part = part.cut(cyl(12.5, 40, (0, 100, 31), (0, 1, 0)))        # latch screw bore
