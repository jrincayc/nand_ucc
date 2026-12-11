# Bracket from a plate side to the conductor back bar. Frame: x across, y out of the plate side, z up. Bolt holes d11 into the plate
# (two, along y from y=0) and d8.5 tapped into the end for the back bar. Variants: bottom (on the base plate), top (on the top plate).
from lib.features import *

def make(l=60, xs=(10, 90), z0=7.5):
    p = box(0, 0, 0, 100, l, 15)
    for x in xs:
        p = p.cut(cyl(11, 25, (x, 0, z0), (0, 1, 0)))
    for x in (40, 60):
        p = p.cut(cyl(8.5, 20, (x, l-20, z0), (0, 1, 0)))
    return p
variants = {"bottom": (), "top": (60, (10, 80))}
part = make()
