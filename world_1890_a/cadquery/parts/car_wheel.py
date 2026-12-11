# Flanged wheel of the rail car: flange d110 x 8 on the inner side, tread d90 x 40, bore d25 (pressed on the axle). Axis z, flange at z=0.
from lib.features import *

part = cyl(110, 8).union(cyl(90, 40, (0, 0, 8))).cut(cyl(25, 48))
