# Fibre strip under a contact leaf (README steps 106, 107): 1.5 mm vulcanised fibre 8 wide, one d3 hole; insulates the leaf. Frame: x 0..8, y 0..1.5, z 0..l. Variant short is 10 long.
from lib.features import *

def make(l=30):
    return box(0, 0, 0, 8, 1.5, l).cut(cyl(3, 1.5, (4, 0, l/2), (0, 1, 0)))

variants = {"short": (10,)}
part = make()
