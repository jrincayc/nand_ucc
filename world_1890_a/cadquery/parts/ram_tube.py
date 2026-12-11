# Ram of the boom: seamless tube, axis x, x 0..470 from the rear end; key slot on top.
from lib.features import *

part = cyl(140, 470, (0, 0, 0), (1, 0, 0)).cut(cyl(120, 470, (0, 0, 0), (1, 0, 0)))
part = part.cut(box(90, -6, 64, 380, 12, 10))                  # slot for the bush rib
for x in (66, 86):
    part = part.cut(cyl(9, 15, (x, 55, 0), (0, 1, 0)))         # shoe bolts through the +y wall
