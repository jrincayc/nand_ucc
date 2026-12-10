# Cradle gripper body. z=0 bottom, centre x=0 y=0. Channel open at the bottom holds the screw and the jaw nuts.
from lib.features import *

r = 65*math.sqrt(0.5)
part = box(-180, -60, 0, 360, 120, 40).cut(box(-170, -30, -1, 340, 60, 26))
part = part.cut(cyl(16.1, 11, (-181, 0, 12.5), (1, 0, 0))).cut(cyl(16.1, 11, (170, 0, 12.5), (1, 0, 0)))
for x in (-r, r):
    for y in (-r, r):
        part = part.cut(cyl(10.2, 20, (x, y, 20)))             # M12 on pcd130 from the top
