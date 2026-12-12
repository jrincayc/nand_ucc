# Fishplate joining two rail bars end to end (car_rail is 60 x 15 and 1500 long): flat bar 200 x 60 x 10 with four d9 holes (2 per rail, 25 and 175 along).
# Frame: x 0..200 along the rail, y 0..60 across, z 0..10.
from lib.features import *

part = box(0, 0, 0, 200, 60, 10)
for x in (25, 65, 135, 175):
    part = part.cut(cyl(9, 10, (x, 30, 0)))
