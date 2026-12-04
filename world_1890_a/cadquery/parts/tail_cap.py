# Rear cap holding the screw collar.
from lib.features import *

part = box(-35, -25, -102, 50, 50, 12).cut(cyl(8.02, 12, (0, 0, -102)))
for x in (-20, 8):
    for y in (-17, 17):
        part = part.cut(cyl(5.5, 12, (x, y, -102)))
