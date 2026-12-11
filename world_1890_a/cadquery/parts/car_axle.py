# Axle of the rail car, along z in the part frame: d25 x 820, keyseat 6 x 3 over z 506..526 (the drive gear at x_d 96..116 when the axle starts at x_d -410).
from lib.features import *

part = cyl(25, 820).cut(keyseat(25, 6, 3, 506, 20))
