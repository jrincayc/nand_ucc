# Conductor bar (brass flat): 6 wide, 2.5 thick, 0.5 proud of the strip face. Frame: x centred, y -0.5..2, z length.
from lib.features import *

def make(l=740):
    return box(-3, -0.5, 0, 6, 2.5, l)
variants = {"column": (740,), "boom": (330,), "track": (1480,), "cross": (140,)}
part = make()
