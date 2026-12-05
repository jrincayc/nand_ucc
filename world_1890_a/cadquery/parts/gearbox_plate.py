# Inner (a) and outer (b) gearbox plates, in lathe x, y.
from lib.features import *

t = 10
S1, S2, S3, IDLER = (-72, -65.5), (-72, -160), (0, -160), (-49.24, -18.19)
ties = [(25, -60), (-135, -100), (-5, -228)]
mounts = [(-55, -140), (-55, -180)]            # to the bed end plate
def make(inner):
    p = box(-145, -240, 0, 185, 195, t)
    if inner:
        p = p.union(box(-110, -45.01, 0, 80, 50.01, t))
        p = p.cut(cyl(12.02, t, (*IDLER, 0)))
    for x, y in (S1, S2, S3):
        p = p.cut(cyl(22.02, t, (x, y, 0)))
    if not inner:
        for y in (-220, -204):
            p = p.cut(cyl(8.5, t, (-36, y, 0)))
    for x, y in ties:
        p = p.cut(cyl(8.5, t, (x, y, 0)))
    if inner:
        for x, y in mounts:
            p = p.cut(cyl(8.5, t, (x, y, 0))).cut(cyl(14, 8.5, (x, y, t-8.5)))
    return p
variants = {"a": True, "b": False}
part = make(True)
