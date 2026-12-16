# Leg of the cross slide module's support (README step 84): steel plate x -122..-110, y -116..-76, z -30..30, on the outer face of the -x cross screw bracket (`xbr_n`). The bracket's two M5 saddle bolts (y -88, z +-22) pass through it from counterbored holes (d10 x 5 from x -122) and clamp both; the leg's lower edge presses on the bracket plate bottom edge at y -96. Two M5 screws along x at y -107, z +-20 (clearance d5.5, counterbore d10 x 5 from x -110) tie the bar to it.
from lib.features import *
part = box(-122, -116, -30, 12, 40, 60)
for z in (-22, 22):
    part = part.cut(cyl(5.5, 12, (-122, -88, z), (1, 0, 0))).cut(cyl(10, 5, (-122, -88, z), (1, 0, 0)))
for z in (-20, 20):
    part = part.cut(cyl(5.5, 12, (-122, -107, z), (1, 0, 0))).cut(cyl(10, 5, (-115, -107, z), (1, 0, 0)))
