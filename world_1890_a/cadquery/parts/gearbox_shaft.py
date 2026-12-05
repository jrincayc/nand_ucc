# Input and middle shafts. z from 0.
from lib.features import *

def make(length, keys, d=15, w=4, depth=2):
    p = cyl(d, length).faces("<Z or >Z").edges().chamfer(0.5)
    for z, l in keys:
        p = p.cut(keyseat(d, w, depth, z, l))
    return p
# input: starts at lathe z=282; middle: at z=300
# jack: at z=124 (pulley, two clutches); counter: at z=200 (two gears, pulley)
variants = {"input": (234, [(2, 12), (32, 12), (68, 12), (104, 12)]),
            "middle": (216, [(122, 12), (158, 12)]),
            "jack": (232, [(5, 60), (116, 20), (166, 20)], 25, 6, 3),
            "counter": (200, [(20, 20), (70, 20), (160, 40)], 25, 6, 3)}
part = make(*variants["input"])
