# Outer tube of the boom: seamless tube, axis x, x 30..530 in the boom frame.
from lib.features import *

part = cyl(170, 500, (30, 0, 0), (1, 0, 0)).cut(cyl(150, 500, (30, 0, 0), (1, 0, 0)))
part = part.cut(box(120, 70, -24, 352, 20, 48))                      # slot for the ram shoe, +y side
