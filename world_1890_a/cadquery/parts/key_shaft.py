# Shaft of the key turner: d16, 120 long, blind bore d10 at the front end holds the drive key (cross pin d3), keyseat 4 x 2 at the rear
# end for the coupling of the axis module. Frame: axis z, rear end z=0, front end z=120.
from lib.features import *

part = cyl(16, 120)
part = part.cut(cyl(10.02, 24, (0, 0, 96)))                     # socket of the drive key
part = part.cut(cyl(3, 16, (-8, 0, 102), (1, 0, 0)))            # cross pin hole d3 (6 from the key end, as in the key)
part = part.cut(keyseat(16, 4, 2, 0, 30))                       # coupling key
