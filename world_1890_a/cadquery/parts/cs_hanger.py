# Hanger carrying the cross-slide conductor shoe from the saddle's +z end face. Frame: x centred (+-22), y as the lathe frame (after the centre-height shift),
# z 0 = the saddle end face (zc+90). Base plate z 0..6 (two M5 into the saddle at y -108, x +-12), shelf z 0..11 at y -86..-82.5 clear of the saddle top,
# upright plate z 5..11 (y -86..-42, clear of the tailstock barrel at y -40) to which the shoe (its back face at z 5) is bolted by two M6 at y -72 and -56.
from lib.features import *
part = (box(-22, -124, 0, 44, 40, 6).union(box(-22, -86, 0, 44, 3.5, 11)).union(box(-22, -86, 5, 44, 44, 6)))
for x in (-12, 12):
    part = part.cut(cyl(5.5, 6, (x, -108, 0)))
for y in (-72, -56):
    part = part.cut(cyl(6.8, 6, (-10, y, 5))).cut(cyl(6.8, 6, (10, y, 5)))
