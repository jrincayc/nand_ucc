# Yoke of the selector's step magnet: soft iron, base on the plate (z 0..4, y -33..-4) and back plate (y -33..-29, z 0..30) with a d8 hole at z 20 for the core.
# Origin: plate face under the pole face (pole at y 0 in this frame; the assembly puts the pole 3.8 mm from the lever pad).
from lib.features import *

part = box(-12, -33, 0, 24, 29, 4).union(box(-12, -33, 0, 24, 4, 30)).cut(cyl(8, 4, (0, -33, 20), (0, 1, 0)))
for y in (-27, -9):
    part = part.cut(cyl(4.2, 4, (0, y, 0)))
