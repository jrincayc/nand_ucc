# Crank disc d30 x 6 for the fork crank: bore d15.02, keyway, press hole d5 for the crank pin at radius 10.
from lib.features import *
part = cyl(30, 6).cut(cyl(15.02, 6)).cut(box(-2, 7.5, 0, 4, 2.5, 6)).cut(cyl(5, 6, (10, 0, 0)))
