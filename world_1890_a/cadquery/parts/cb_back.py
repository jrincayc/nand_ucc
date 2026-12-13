# Backing plate of the carriage conductor strips (lathe bed, -x side). Frame: x 0..10 (strips on the x=10 face), y up from the bench (0..144), z 0..760.
# Two cond_strip (42 wide) stack on the x=10 face (bench heights 56..98 and 98..140); three plate_foot angle feet on the x=0 face.
from lib.features import *

part = box(0, 0, 0, 10, 144, 760)
for z in (15, 745):                                        # strip screws M5, one per strip per end
    for y in (77, 119):
        part = part.cut(cyl(5.5, 10, (0, y, z), (1, 0, 0)))
for zf in (110, 380, 650):                                 # angle feet: two M8 each at y 20 and 36
    for y in (20, 36):
        part = part.cut(cyl(8.5, 10, (0, y, zf), (1, 0, 0)))
