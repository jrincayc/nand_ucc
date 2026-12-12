# Sled under the main motor: slides along x to tension the belt (43 of travel), bolted down through slots.
from lib.features import *

part = box(0, 0, 0, 400, 30, 175)
for x0, x1 in ((50, 93), (307, 350)):
    for z in (70, 105):
        part = part.cut(cyl(17, 30, (x0, 0, z), (0, 1, 0))).cut(cyl(17, 30, (x1, 0, z), (0, 1, 0)))
        part = part.cut(box(x0, 0, z-8.5, x1-x0, 30, 17))
for x in (80, 320):
    for z in (35, 140):
        part = part.cut(cyl(10.2, 16, (x, 14, z), (0, 1, 0)))    # M12 tapped, 16 deep
part = part.cut(cyl(14, 20, (380, 15, 87.5), (1, 0, 0)))          # M16 tapped in the end face, pull rod
