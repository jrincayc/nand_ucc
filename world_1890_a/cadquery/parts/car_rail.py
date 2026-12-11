# Rail of the track: steel flat bar 60 x 15 x 1500 laid on the bench, six bolts. Frame: centred in x and y, bottom z=0.
from lib.features import *

part = box(-30, -750, 0, 60, 1500, 15)
for k in range(6):
    part = part.cut(cyl(11, 15, (0, -625+250*k, 0)))
