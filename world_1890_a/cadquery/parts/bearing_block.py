from lib.features import *
# z = spindle axis, y = up, axis at origin; sits on the headstock base
wid, drop = 120, 100
bush_od = 56
def make(length):
    p = box(-wid/2, -drop, 0, wid, drop, length).cut(cyl(bush_od, length))
    for x in (-45, 45):
        p = p.cut(cyl(6.75, 22, (x, 0, length/2), (0, -1, 0)))          # cap M8
        for z in (12, length-12):
            p = p.cut(cyl(8.5, 20, (x, -drop, z), (0, 1, 0)))           # base M10
    for y in (-10, 10):
        p = p.cut(cyl(4.2, 12, (54, y, 0)))                              # detent bracket M5
    return p
variants = {"front": 65, "rear": 43}
part = make(variants["front"])
