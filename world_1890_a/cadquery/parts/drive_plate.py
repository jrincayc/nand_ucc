# Plate of the two-speed spindle drive, in lathe x, y. Two used: p0 (z 200, blind holes) and p1 (z 330, through holes for the shift screw).
import math
from lib.features import *

t = 12
J, C = (300, -100), (396, -100)                  # jackshaft, countershaft
ties = [(225, -60), (230, -225), (450, -225)]
feet = [(300, -220), (300, -204), (396, -220), (396, -204)]
SCREW, POSTS = (250, -185), [(215, -150), (285, -150)]
_d = math.dist(J, SCREW)
GUIDE = (round(SCREW[0]+30*(SCREW[1]-J[1])/_d, 3), round(SCREW[1]-30*(SCREW[0]-J[0])/_d, 3))      # 30 mm beside the screw, square to the fork
def make(first):
    part = box(180, -240, 0, 285, 190, t)
    for x, y in (J, C):
        part = part.cut(cyl(32.02, t, (x, y, 0)))
    for x, y in ties+feet:
        part = part.cut(cyl(8.5, t, (x, y, 0)))
    if first:                                        # plate 0 (z 200): blind holes in the inner face z 212
        return part.cut(cyl(8.2, 8, (*SCREW, t-8))).cut(cyl(10.2, 8, (*GUIDE, t-8)))
    part = part.cut(cyl(13, t, (*SCREW, 0))).cut(cyl(10.2, 8, (*GUIDE, 0)))     # plate 1 (z 330): inner face 330
    for q in POSTS:
        part = part.cut(cyl(5.2, t, (*q, 0)))
    return part
variants = {"p0": (True,), "p1": (False,)}
part = make(True)
