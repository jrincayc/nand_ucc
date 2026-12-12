# Keyed sleeve coupling between the worm shaft and the axis module shaft (both d15); axis z, 28 long, OD 30, keyway 4 x 2 along the bore.
from lib.features import *

part = cyl(30, 28).cut(cyl(15.02, 28)).cut(box(-2, 7.5, 0, 4, 2.5, 28))
