# Insulating sleeve under the collector rings: OD36 ID30, 39 long, four radial d5 wire holes at ring mid heights, 90 degrees apart.
from lib.features import *

part = cyl(36, 39).cut(cyl(30, 39))
for k, d in enumerate(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))):
    part = part.cut(cyl(5, 18, (0, 0, 6+9*k), d))
