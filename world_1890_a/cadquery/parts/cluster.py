# Sliding gear cluster: driven gears on one keyed hub, with a groove for the shift fork at the high-z end.
# z=0 at the first gear's low face; teeth of every gear start with one tooth on +x.
from lib.features import *

from lib.gear import spur
def make(m, teeth, pitch, width, bore, key, hub, collar, groove):
    gz = [pitch*i for i in range(len(teeth))]
    top = gz[-1]+width
    p = cyl(hub, top)
    for z, n in zip(gz, teeth):
        p = p.union(spur(m, n, width, ch=m).translate((0, 0, z)))
    gw = 8
    p = (p.union(cyl(collar, 4, (0, 0, top))).union(cyl(groove, gw, (0, 0, top+4)))
         .union(cyl(collar, 4, (0, 0, top+4+gw))))
    L = top+8+gw
    return p.cut(cyl(bore, L)).cut(box(bore/2-1, -key/2, 0, 1+key/2, key, L))
# m, teeth, pitch, width, bore, key, hub d, collar d, groove d
variants = {"a": (1.5, (63, 72, 49), 28, 12, 15.02, 4, 28, 34, 24),
            "b": (1.5, (48, 64), 14, 12, 15.02, 4, 28, 34, 24),
            "s": (2, (48, 72), 22, 20, 25.02, 6, 44, 50, 40)}
part = make(*variants["a"])
