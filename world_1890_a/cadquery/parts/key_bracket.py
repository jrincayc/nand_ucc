# Bracket of the chuck key turner's module (README step 103): a steel channel between the module's output face (x -90) and the lower block's rear face (x -60).
# Frame as the key body: key axis y 0, z -50, along x. Plate A x -90..-82 (y +-40, z -90..-10) takes the module's four M5 bolts on the 70 square (y +-35, z -50 +-35);
# plate B x -68..-60 (y +-35, z -80..-20) lies on the block face and takes four M8 (d9 holes at y +-22, z -50 +-22; taps in the block are not drawn);
# two webs x -82..-68, y +-27..+-35 join them. d28 bore on the axis through both plates for the shaft and its pilot.
from lib.features import *

part = box(-90, -40, -90, 8, 80, 80).union(box(-68, -35, -80, 8, 70, 60))
for s in (-1, 1):
    part = part.union(box(-82, 27 if s > 0 else -35, -80, 14, 8, 60))
part = part.cut(cyl(28, 30, (-90, 0, -50), (1, 0, 0)))
for y in (-35, 35):
    for z in (-85, -15):
        part = part.cut(cyl(5.5, 8, (-90, y, z), (1, 0, 0)))
for y in (-22, 22):
    for z in (-72, -28):
        part = part.cut(cyl(9, 8, (-68, y, z), (1, 0, 0)))
