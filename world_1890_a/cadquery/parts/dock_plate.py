# Fixed half of the arm dock: two cones, one flat, one central pull stud. Top face z=0.
from lib.features import *

t = 15
seats = [(-150, -110), (-150, 110), (150, 0)]
part = box(-180, -140, -t, 360, 280, t)
for x, y in seats+[(0, 0)]:
    part = part.cut(cyl(16, t, (x, y, -t)))
for x in (-90, 90):
    for y in (-120, 120):
        part = part.cut(cyl(13, t, (x, y, -t)))                # to its support
