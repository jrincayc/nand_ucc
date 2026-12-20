# Body of the chuck key turner. Frame: centre x=y=0, z=0 bottom of the main block, z=40 top (tool seats as on the gripper body).
# A lower block under x -60..30 carries the key shaft on the axis y=0, z=-50 in two bronze bushes (bore d24, bushes pressed in).
from lib.features import *

part = box(-150, -60, 0, 250, 120, 40).union(box(-60, -35, -80, 90, 70, 80))
part = part.cut(cyl(24, 90, (-60, 0, -50), (1, 0, 0)))          # bush bore along the key axis
for x, y in ((-80, -50), (80, -50), (0, 50)):
    part = part.cut(cyl(16, 15, (x, y, 25)))                    # spigots of the two cones and the flat (tool seats)
part = part.cut(cyl(14, 15, (0, 0, 25)))                        # M16 tapped hole for the pull stud
for y in (-51, -38, 38, 51):
    part = part.cut(cyl(12, 40, (-125, y, 0)))                  # sleeves of the four contact posts
for y in (-50, 50):
    part = part.cut(cyl(16, 12, (-60, y, 0)))                   # holes for the stand cones (tool stand)
for _y in (-22, 22):
    for _z in (-72, -28):
        part = part.cut(cyl(6.8, 14, (-60, _y, _z), (1, 0, 0)))    # M8 taps for the module bracket (step 112)
