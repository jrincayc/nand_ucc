# Tie of the rail car: bar across the car between the side frames; the dock plate stands on posts on three of them.
# Frame: centred in y, bottom z=0, x -290..290 (touches the inner faces of the side frames). Post spigot holes at x -120 and 240 (used as needed).
from lib.features import *

part = box(-290, -20, 0, 580, 40, 50)
for x in (-290, 270):
    part = part.cut(cyl(8.5, 20, (x, 0, 25), (1, 0, 0)))       # M10 tapped, from the ends
for x in (-120, 240):
    part = part.cut(cyl(12, 28, (x, 0, 22)))                   # spigot of a post
