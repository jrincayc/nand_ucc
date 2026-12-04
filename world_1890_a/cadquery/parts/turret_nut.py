from lib.features import *
od, bore, ht = 36, 16, 12
part = cyl(od, ht, (0, 0, 0), (0, 1, 0)).cut(cyl(bore, ht, (0, 0, 0), (0, 1, 0)))
for a in range(0, 360, 90):
    part = part.cut(box(od/2-3, 4, -3, 4, 8, 6).rotate((0, 0, 0), (0, 1, 0), a))
