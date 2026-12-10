# Top plate of the lift column. z=0 on the underside; rods in blind sockets, screw through.
from lib.features import *

part = box(-110, -110, 0, 85, 220, 20)
for y in (-80, 80):
    part = part.cut(cyl(50, 15, (-60, y, 0)))                  # rod sockets
    part = part.cut(cyl(8.5, 30, (-110, y, 8), (1, 0, 0)))     # M10 set screws on the rods
part = part.cut(cyl(16.1, 20, (-60, 0, 0)))                    # screw journal
