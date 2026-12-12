# End stop of the rail car track (four used: one at each end of each rail line, just outside the rail end): block 60 x 40 x 100 on the bench,
# trip face towards the track. Frame: x 0..60 across, y 0..40 along the rails (trip face at y=0 for the +y end), z 0 on the bench; two d9 holes.
from lib.features import *

part = box(0, 0, 0, 60, 40, 100)
for x in (15, 45):
    part = part.cut(cyl(9, 100, (x, 20, 0)).intersect(box(x-5, 15, 0, 10, 10, 20)))
