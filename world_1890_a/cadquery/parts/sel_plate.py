# Mount plate of the carriage selector (stepping switch), local frame: shaft axis on z through the origin, plate z 0..6, x -70..50 (along the bed), y -68..32.
# Two M5 clearance holes at (10, 25) and (40, 25) go into tapped holes in the saddle's -x face; d8.2 shaft hole; three d4.2 stand-off holes at r 25; two M4 for the step magnet at (-47, -28) and (-47, -10); d6 holes at (-56, 6) and (-12, -40) for the lever and detent pivot posts; d4.2 holes at (-64, -20), (-30, 28) and (-30, -20) for the spring anchor pins.
from lib.features import *
import math

part = box(-70, -68, 0, 120, 100, 6).cut(cyl(8.2, 6))
for x in (10, 40):
    part = part.cut(cyl(5.5, 6, (x, 25, 0)))
for a in (90, 210, 330):
    part = part.cut(cyl(4.2, 6, (25*math.cos(math.radians(a)), 25*math.sin(math.radians(a)), 0)))
for y in (-28, -10):
    part = part.cut(cyl(4.2, 6, (-47, y, 0)))
for q in ((-56, 6), (-12, -40)):
    part = part.cut(cyl(6, 6, (*q, 0)))
for q in ((-64, -20), (-30, 28), (-30, -20)):
    part = part.cut(cyl(4.2, 6, (*q, 0)))
