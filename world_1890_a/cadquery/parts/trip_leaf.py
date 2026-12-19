# Leaf of an end or home contact (README steps 106, 107): 0.5 mm spring bronze strip 8 wide, one d3 hole for the M3 screw (stock, not drawn).
# Lies on a 1.5 mm fibre strip (`trip_fibre`); pressed pose (flat against the part that presses it). Free pose (not drawn): bowed 2 mm proud.
# Frame: x 0..8, y 0..0.5 (thickness), z 0..l. Variant short is 10 long (the home contact of the turntable).
from lib.features import *

def make(l=30):
    return box(0, 0, 0, 8, 0.5, l).cut(cyl(3, 0.5, (4, 0, l/2), (0, 1, 0)))

variants = {"short": (10,)}
part = make()
