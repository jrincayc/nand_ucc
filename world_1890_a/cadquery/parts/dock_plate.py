# Fixed half of the arm dock: a three-spoke plate, seats 300 from the stud, so the stud sits 150 from every edge.
# Two cones, one flat, one central pull stud. Top face z=0.
from lib.features import *

t = 30
seats = [(-150, -260), (-150, 260), (300, 0)]                   # cone, cone, flat
part = bar(*seats[0], 60, t, -t, 40)
for s in seats[1:]:
    part = part.union(bar(*s, 60, t, -t, 40))
for x, y in seats+[(0, 0)]:
    part = part.cut(cyl(16, t, (x, y, -t)))
for x, y in seats:
    k = 1-60/math.hypot(x, y)
    part = part.cut(cyl(13, t, (x*k, y*k, -t)))                # to its support, 60 inboard of each seat
for x in (44, 60):
    for y in (-14, 14):
        part = part.cut(cyl(12, t, (x, y, -t)))                # sleeves of the four contact posts
