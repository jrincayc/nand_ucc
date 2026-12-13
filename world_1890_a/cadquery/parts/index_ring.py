# Index ring of the turret, one turned piece: flange d52 x 4 (two d4 dowel holes at y +-22 join it to the body top), tube d26 x 12, ring gear module 2, 34 teeth, 5 wide at z 16..21; bore d16.5 over the post thread.
# The tube lifts the gear above the tool holders (top y 76, 80.2 when the body is lifted), so the index pinion can reach it. Axis z, z 0..21 (placed with z 0 on the body top).
from lib.features import *
from lib.gear import spur
part = cyl(52, 4).union(cyl(26, 12, (0, 0, 4))).union(spur(2, 34, 5).translate((0, 0, 16))).cut(cyl(16.5, 21))
for y in (-22, 22):
    part = part.cut(cyl(4, 4, (0, y, 0)))
