# Module bracket of a shift screw: 120 x 90 x 8 plate; module end face bolts to it (M5 on a 70 square), two posts below take it to a gear plate.
# Local frame: shaft axis at the origin, plate z 0..8. post: (px, +-35).
from lib.features import *

def make(px):
    p = box(-60, -45, 0, 120, 90, 8).cut(cyl(25, 8))
    for sx in (-35, 35):
        for sy in (-35, 35):
            p = p.cut(cyl(5.2, 8, (sx, sy, 0)))
    return p
# posts under the plate sit at the module bolts on one side: px = -35 (b: toward -x) or +35 (a, s)
variants = {"a": (35,), "s": (35,)}
part = make(35)
