# Side frame of the rail car: a steel bar along the rail direction (y), carries the axle bearings at its ends and the three ties.
# Frame: centred in x and y, bottom z=0. Left frame as drawn (inner face at +x); the right frame is the same part turned 180 degrees about z.
from lib.features import *

part = box(-30, -320, 0, 60, 640, 50)
for y in (-290, 290):
    part = part.cut(cyl(35, 60, (-30, y, 25), (1, 0, 0)))      # bearing bores for the bronze bushes
for y in (-208, 0, 208):
    part = part.cut(cyl(11, 60, (-30, y, 25), (1, 0, 0)))      # M10 bolts to the ties
for _x in (-15, 15):
    part = part.cut(cyl(6.8, 10, (_x, -320, 25), (0, 1, 0)))        # M8 taps for the module bracket (README step 112), at the y -320 end
