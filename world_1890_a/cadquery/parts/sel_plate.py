# Mount plate of the carriage selector (stepping switch), local frame: shaft axis on z through the origin, plate z 0..6, x -70..50 (along the bed), y -68..32.
# Two M5 clearance holes at (10, 25) and (40, 25) go into tapped holes in the saddle's -x face; d8.2 shaft hole; three d4.2 stand-off holes at r 25; four M4 for the two magnets (x -52).
from lib.features import *
import math

part = box(-70, -68, 0, 120, 100, 6).cut(cyl(8.2, 6))
for x in (10, 40):
    part = part.cut(cyl(5.5, 6, (x, 25, 0)))
for a in (90, 210, 330):
    part = part.cut(cyl(4.2, 6, (25*math.cos(math.radians(a)), 25*math.sin(math.radians(a)), 0)))
for x in (-52,):
    for y in (-60, -24, -18, 18):
        part = part.cut(cyl(4.2, 6, (x, y, 0)))
