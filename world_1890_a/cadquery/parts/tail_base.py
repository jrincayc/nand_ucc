# Tailstock base: slides on both bars. z=0 is its headstock-side face.
from lib.features import *

part = (box(-88, -120, -90, 176, 24, 90)
        .union(box(28, -135, -90, 11.98, 15.01, 90))             # guide tongue
        .union(box(-34, -135, -90, 10, 15.01, 90))               # gib tongue
        .union(box(-47, -96.01, -90, 10, 12.01, 90))             # set-over lugs
        .union(box(17, -96.01, -90, 10, 12.01, 90)))
for x in (-13, 6):                                               # body screws, from below
    for z in (-70, -20):
        part = part.cut(cyl(10.5, 24, (x, -120, z), (0, 1, 0))).cut(cyl(17, 10, (x, -120, z), (0, 1, 0)))
for x in (-79, 79):                                              # clamp screws
    part = part.cut(cyl(10.5, 24, (x, -120, -45), (0, 1, 0)))
for x in (-62, 48):                                              # M16 lift studs, over the centre of mass
    part = part.cut(cyl(14, 20, (x, -96, -12), (0, -1, 0)))
for z in (-70, -20):
    part = (part.cut(cyl(5, 10, (-47, -90, z), (1, 0, 0))).cut(cyl(5, 10, (27, -90, z), (-1, 0, 0)))
                .cut(cyl(5, 10, (-24, -128, z), (-1, 0, 0))))    # gib screws
