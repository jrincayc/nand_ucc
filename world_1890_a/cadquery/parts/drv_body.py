# Body of the nut driver tool. Frame: centre x=y=0, z=0 bottom of the main block, z=40 top (tool seats as on the gripper body).
# A gear block x 60..215 reaches 30 below the main block; a pocket open to the +y side holds the wheel (x 105) and pinion (x 162);
# bronze bushes in the roof and floor carry the spindle at x 105; the pinion shaft of the axis module comes up through the floor at x 162.
from lib.features import *

part = box(-150, -60, 0, 365, 120, 40).union(box(60, -60, -30, 155, 120, 30))
part = part.cut(box(62, -46, -5, 133, 107, 25))                # gear pocket, open to +y
part = part.cut(cyl(30, 20, (105, 0, 20))).cut(cyl(30, 25, (105, 0, -30)))     # bush bores in roof and floor
part = part.cut(cyl(12, 25, (162, 0, -30)))                    # pinion shaft hole through the floor
for x in (127, 197):
    for y in (-35, 35):
        part = part.cut(cyl(4.2, 12, (x, y, -30)))               # M5 taps for the module's four through bolts (70 square about x 162)
for x, y in ((-80, -50), (80, -50), (0, 50)):
    part = part.cut(cyl(16, 15, (x, y, 25)))                   # spigots of the two cones and the flat (tool seats)
part = part.cut(cyl(14, 15, (0, 0, 25)))                       # M16 tapped hole for the pull stud
for y in (-51, -38, 38, 51):
    part = part.cut(cyl(12, 40, (-125, y, 0)))                 # sleeves of the four contact posts
for y in (-50, 50):
    part = part.cut(cyl(16, 12, (-60, y, 0)))                   # holes for the stand cones (tool stand)
