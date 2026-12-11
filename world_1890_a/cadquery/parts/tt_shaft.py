# Pinion shaft of the turntable drive: d15 x 118, keyseats 4 x 2.5 for the pinion (z 17.5..47.5) and the wheel (z 80..92).
from lib.features import *

part = cyl(15, 118)
part = part.cut(keyseat(15, 4, 2.5, 17.5, 30)).cut(keyseat(15, 4, 2.5, 80, 12))
