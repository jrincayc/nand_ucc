# Bridge over the turret post: plate 90 x 174.5 x 14 carrying the clamp-nut module (face centre z +31.5) and the index module (z -53) with their shafts pointing down.
# Turret frame: post axis y through the origin, plate y 0..14 (placed at y 94). Post bore d16.2 with a d38.2 pocket from the top for the lock nut, dowel hole d4 at x 10, d25 shaft holes, M5 through-holes on 70 squares.
from lib.features import *
MODS = (31.5, -53.0)
part = box(-45, 0, -98, 90, 14, 174.5)
part = part.cut(cyl(16.2, 14, (0, 0, 0), (0, 1, 0))).cut(cyl(38.2, 12, (0, 2, 0), (0, 1, 0))).cut(cyl(4, 2, (10, 0, 0), (0, 1, 0)))
for mz in MODS:
    part = part.cut(cyl(25, 14, (0, 0, mz), (0, 1, 0)))
    for dx in (-35, 35):
        for dz in (-35, 35):
            part = part.cut(cyl(5.2, 14, (dx, 0, mz+dz), (0, 1, 0)))
for z in (-60, 10):                                              # M5 taps in both end faces (x +-45) for the terminal strips (README step 66)
    part = part.cut(cyl(4.2, 8, (45, 7, z), (-1, 0, 0))).cut(cyl(4.2, 8, (-45, 7, z), (1, 0, 0)))
