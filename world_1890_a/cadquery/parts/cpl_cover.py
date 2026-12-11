# Cover of the tool-changer hub: retains the slide (0.2 clearance) and carries the wrist bolts. Bottom z=0.
from lib.features import *

r = 65*math.sqrt(0.5)
part = box(-70, -90, 0, 140, 230, 20)
for x in (-50, 50):
    for y in (-60, 0, 60):
        part = part.cut(cyl(13, 20, (x, y, 0)))                # M12 into the hub
for x in (-r, r):
    for y in (-r, r):
        part = part.cut(cyl(13, 20, (x, y, 0)))                # wrist bolts pass through
part = part.cut(box(-60, 115, 0, 120, 25, 8))                   # wire channel under the cover, open at the end y=140
part = part.cut(box(-10, -5, 0, 20, 125, 8)).cut(cyl(10, 20, (0, 0, 0)))   # wires inward to the centre, then up to the wrist head
