from lib.features import *
# origin: lower inner corner at the tail end; x outward, y up, z toward headstock
wid, ht, length = 30, 80, 970
part = box(0, 0, 0, wid, ht, length)
for z in (45, 55, 390, 410, 605, 615):                   # brackets, spacer: M8 through
    part = (part.cut(cyl(8.5, wid, (0, 40 if z not in (390, 410) else 6, z), (1, 0, 0)))
                .cut(cyl(14, 9, (wid-9, 40 if z not in (390, 410) else 6, z), (1, 0, 0))))
for z in (810, 900):                                     # headstock base M10
    part = part.cut(cyl(8.5, 22, (20, ht, z), (0, -1, 0)))
for y in (20, 60):                                       # end plates M8
    part = part.cut(cyl(6.75, 22, (15, y, 0))).cut(cyl(6.75, 22, (15, y, length), (0, 0, -1)))
