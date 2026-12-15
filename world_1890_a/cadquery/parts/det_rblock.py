# Stoneware cradle block under the hold resistor (README step 77): 44 x 28 x 17, a d31 groove along z (axis 26.5 above the foot, 9.5 above the block top, so the groove is 6 deep at the middle) holds the tube (wire envelope od 30.6, 0.2 gap). Two per resistor. Foot at y 0.
from lib.features import *
part = box(-22, 0, 0, 44, 17, 28).cut(cyl(31, 28, (0, 26.5, 0)))
