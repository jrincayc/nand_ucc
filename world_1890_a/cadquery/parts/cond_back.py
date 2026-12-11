# Steel backing bar of the column conductor strip. Frame: x 0..40, y 0..10, z 0..790. Two bolt holes d11 at each end through the thickness.
from lib.features import *

part = box(0, 0, 0, 40, 10, 790)
for x in (10, 30):
    for z in (7.5, 785):
        part = part.cut(cyl(11, 10, (x, 0, z), (0, 1, 0)))
