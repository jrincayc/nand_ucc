# Receiving or output station: two cones and one flat. Top face z=0; screwed to the bench.
from lib.features import *

t = 12
def make(length, za):
    p = box(-100, -length/2, -t, 200, length, t)
    p = p.cut(cyl(10, t, (60, 0, -t)))                          # pad spigot, press fit (the pad is the grounded return of the seated contact)
    for y in (-za, za):                                          # cone spigots in fibre sleeves (st_sleeve): 16 hole, 22 x 2 counterbore
        p = p.cut(cyl(16, t, (-60, y, -t))).cut(cyl(22, 2, (-60, y, -2)))
    for x in (-85, 85):
        for y in (-length/2+15, length/2-15):
            p = p.cut(cyl(9, t, (x, y, -t)))
    return p
variants = {"long": (340, 150), "short": (140, 50)}
part = make(*variants["long"])
