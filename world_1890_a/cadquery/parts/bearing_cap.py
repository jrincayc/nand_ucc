from lib.features import *
wid, rise, shim = 120, 45, 0.5
bush_od = 56
def make(length):
    p = box(-wid/2, shim, 0, wid, rise-shim, length).cut(cyl(bush_od, length))
    for x in (-45, 45):
        p = p.cut(cyl(9, rise, (x, 0, length/2), (0, 1, 0)))
    return p.cut(cyl(5, rise, (0, 0, length/2), (0, 1, 0)))            # oil hole
variants = {"front": 65, "rear": 43}
part = make(variants["front"])
