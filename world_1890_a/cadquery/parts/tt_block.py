# Bearing block of the worm shaft (two used): 31 x 50 x 12 plate standing on end; frame z=0 on the base, axis y; bush bore d22 at x 15.5, z 40.
# Block: x 0..31, y 0..12, z 0..60 (centre of the bore 40 above the base); two d9 holes through the foot.
from lib.features import *

part = box(0, 0, 0, 31, 12, 60)
part = part.cut(cyl(22, 12, (15.5, 0, 40), (0, 1, 0)))
for x in (6, 25):
    part = part.cut(cyl(9, 12, (x, 6, 0)))
