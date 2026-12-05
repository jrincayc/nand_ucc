# Input and middle shafts. z from 0.
from lib.features import *

def make(length, keys):
    p = cyl(15, length).faces("<Z or >Z").edges().chamfer(0.5)
    for z, l in keys:
        p = p.cut(keyseat(15, 4, 2, z, l))
    return p
# input: starts at lathe z=282; middle: at z=300
variants = {"input": (224, [(2, 12), (32, 12), (68, 12), (104, 12)]),
            "middle": (206, [(122, 12), (158, 12)])}
part = make(*variants["input"])
