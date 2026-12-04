from lib.holder import *
depth, bar = 24, 16.02                    # bar parallel to the spindle
part = blank(depth).cut(cyl(bar, 70, (face-13, 60, -30)))
for z in (-5, 25):
    part = part.cut(cyl(6.75, 10, (face-13, 76, z), (0, -1, 0)))
