# Tailstock body with overhanging barrel; flat +x side clears the turret.
from lib.features import *

part = (box(-35, -96, -90, 50, 126, 90)
        .union(box(-35, -40, -0.01, 50, 70, 145.01))
        .cut(cyl(22, 235, (0, 0, -90)))
        .cut(cyl(16.2, 4.1, (0, 0, -90))))
for x in (-13, 6):
    for z in (-70, -20):
        part = part.cut(cyl(6.75, 14, (x, -96, z), (0, 1, 0)))
for x in (-20, 8):                                               # rear cap M5
    for y in (-17, 17):
        part = part.cut(cyl(4.2, 12, (x, y, -90)))
part = (part.cut(cyl(10, 25, (-35, 0, 110), (1, 0, 0)))          # quill lock
            .cut(cyl(10.25, 12, (-35, 0, 110), (1, 0, 0)))      # M12 for the lock screw
            .cut(cyl(5, 20, (0, 30, 60), (0, -1, 0))))           # quill key screw
