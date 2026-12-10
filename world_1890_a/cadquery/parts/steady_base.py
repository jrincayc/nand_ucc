# Steady rest base. z from -40 to 0.
from lib.features import *

part = (box(-135, -120, -40, 270, 24, 40)
        .union(box(28, -135, -40, 11.98, 15.01, 40))
        .union(box(-34, -135, -40, 10, 15.01, 40)))
for x in (-15, 15):                                              # to frame, from below
    part = part.cut(cyl(8.5, 24, (x, -120, -20), (0, 1, 0))).cut(cyl(14, 10, (x, -120, -20), (0, 1, 0)))
for x in (-125, 125):
    part = part.cut(cyl(10.5, 24, (x, -120, -20), (0, 1, 0)))
part = part.cut(cyl(5, 10, (-24, -128, -20), (-1, 0, 0)))
