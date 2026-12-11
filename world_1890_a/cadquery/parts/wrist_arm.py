# Wrist arm: an L of slab and foot. Slab bolts to the ram head (x 0 at the head's front face); roll axis at x=80, z -240..-200.
from lib.features import *

part = box(0, -50, -240, 130, 100, 40).union(box(0, -50, -240, 30, 100, 280))
for y in (-40, 40):
    for z in (-60, 60):
        part = part.cut(cyl(10.2, 20, (0, y, z), (1, 0, 0)))   # M12 tapped
part = part.cut(cyl(50, 40, (80, 0, -240)))                    # roll bush bore
for y in (-10, 10):
    part = part.cut(cyl(9, 40, (42, y, -240))).cut(cyl(16, 8, (42, y, -240)))   # brush bar bolts, heads in counterbores
part = part.cut(cyl(10, 30, (0, 0, -40), (1, 0, 0)))                 # wire hole from the ram head
