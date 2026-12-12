# Brake drum on the rear end of the worm shaft, axis z: d40 x 20, bore 15.02, keyway 4 x 2.
from lib.features import *

part = cyl(40, 20).cut(cyl(15.02, 20)).cut(box(-2, 7.5, 0, 4, 2.5, 20))
