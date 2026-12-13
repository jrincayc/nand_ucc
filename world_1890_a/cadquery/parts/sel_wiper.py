# Wiper of the selector: spring bronze 0.8 thick, paddle from a d18 hub to a tip at r 21 (toward +x), bore d14 pressed on a fibre sleeve.
from lib.features import *

OUT = [(-9, -9), (9, -9), (9, -3), (21, -2), (21, 2), (9, 3), (9, 9), (-9, 9)]
part = cq.Workplane().polyline(OUT).close().extrude(0.8).cut(cyl(14, 0.8))
