# Drum under the lift column: raises the column 90 mm so the turntable collector fits inside. Bottom z=0 on the table top.
# Wall 20 thick; the column's six M12 bolts pass through it at r 90.
from lib.features import *

part = cyl(200, 90).cut(cyl(160, 90))
for a in (0, 45, -45, 90, -90, 180):
    part = part.cut(cyl(13, 90, (90*math.cos(math.radians(a)), 90*math.sin(math.radians(a)), 0)))
for y in (-10, 10):
    part = part.cut(cyl(9, 25, (79, y, 62), (1, 0, 0)))          # brush bar bolts
