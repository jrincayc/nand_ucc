# Armature disc of the chuck detent coil: soft iron d40 x 8, bore d12.02 on the plunger, spring pocket d26 x 3 on the pole side (z 0), cross pin hole d4 along y at local z 4.
from lib.features import *
part = cyl(40, 8).cut(cyl(12.02, 8)).cut(cyl(26, 3)).cut(cyl(4, 40, (0, -20, 4), (0, 1, 0)))
