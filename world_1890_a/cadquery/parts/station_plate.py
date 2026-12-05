# Receiving or output station: two cones and one flat. Top face z=0; screwed to the bench.
from lib.features import *

t = 12
def make(length, za):
    p = box(-100, -length/2, -t, 200, length, t)
    for x, y in ((-60, -za), (-60, za), (60, 0)):
        p = p.cut(cyl(10, t, (x, y, -t)))                      # post spigots, press fit
    for x in (-85, 85):
        for y in (-length/2+15, length/2-15):
            p = p.cut(cyl(9, t, (x, y, -t)))
    return p
variants = {"long": (340, 150), "short": (140, 50)}
part = make(*variants["long"])
