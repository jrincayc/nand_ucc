# Angle foot: screwed to a gear plate face (2 M8) and down to the bench (2 M8).
# Upright in z 0..10, base toward +z; bench face at y=0.
from lib.features import *

part = box(-20, 0, 0, 40, 45, 10).union(box(-20, 0, 0, 40, 10, 35))
for y in (20, 36):
    part = part.cut(cyl(8.5, 10, (0, y, 0)))
for x in (-10, 10):
    part = part.cut(cyl(8.5, 10, (x, 0, 22), (0, 1, 0)))
