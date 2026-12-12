# Rotating table disc (d200) of the arm's turntable; the worm wheel rim (`turn_rim`) is shrunk on it. z=0 on the underside; lift column bolts on top.
from lib.features import *

part = cyl(200, 30).cut(cyl(60, 30)).cut(cyl(94, 14))          # journal bore; counterbore over the pin flange
for a in range(0, 360, 45):
    part = part.cut(cyl(10.2, 20, (90*math.cos(math.radians(a)), 90*math.sin(math.radians(a)), 10)))   # M12 for the column
