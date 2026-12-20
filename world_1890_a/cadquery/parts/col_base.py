# Base plate of the arm's lift column: bolts to the turntable table. Column frame: table centre, z up from the table top.
from lib.features import *

part = box(-110, -110, 0, 220, 220, 25)
for a in (0, 45, -45, 90, -90, 180):                           # six of the table's eight M12 holes (two clash with rods)
    part = part.cut(cyl(13, 25, (90*math.cos(math.radians(a)), 90*math.sin(math.radians(a)), 0)))
for y in (-80, 80):
    part = part.cut(cyl(50, 20, (-60, y, 5)))                  # rod sockets
    part = part.cut(cyl(8.5, 30, (-110, y, 15), (1, 0, 0)))    # M10 set screws on the rods
part = part.cut(cyl(16.1, 20, (-60, 0, 5)))                    # screw journal socket
part = part.cut(cyl(100, 25, (0, 0, 0)))                         # clears the pivot pin end, nut and washer
for x in (-100, -20):
    part = part.cut(cyl(8.5, 20, (x, 110, 17.5), (0, -1, 0)))     # M10 for the conductor bracket
part = part.cut(cyl(4.2, 10, (-60, 35, 15)))                          # M5 tap for the lift home stud (step 112)
