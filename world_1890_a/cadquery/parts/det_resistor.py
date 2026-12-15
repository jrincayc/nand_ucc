# Hold resistor of the chuck detent, 17 ohm, 25 W: 12 m of d0.3 iron wire (R about 1.41 ohm per metre) wound in a groove of pitch 1.0 on a stoneware tube od30 x id16 x 130 (127 turns); envelope od 30.6 over the tube, wire 0.3 deep. Not yet placed.
from lib.features import *
part = cyl(30, 130).cut(cyl(16, 130)).union(cyl(30.6, 127, (0, 0, 1.5)).cut(cyl(30, 127, (0, 0, 1.5))))
