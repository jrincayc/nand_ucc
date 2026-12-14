# Insulating strip (hard rubber or fibre) with four grooves for the conductor bars. Frame: x across (0..42), y thickness (0..8, groove face y=0), z length.
from lib.features import *

def make(l=750, w=42, n=4):
    p = box(0, 0, 0, w, 8, l)
    for k in range(n):
        p = p.cut(box(4.5+9*k, -1, -1, 6, 3, l+2))             # groove 6 wide, 2 deep
    return p
variants = {"column": (750,), "boom": (336,), "track": (1500,), "cross": (150, 33, 3), "cross4": (150, 42, 4)}
part = make()
