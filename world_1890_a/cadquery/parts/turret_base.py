from lib.features import *
# y up from the cross-slide top; z along bed; index pin on the +x side
side, ht, spigot_d, spigot_l = 84, 22, 24.98, 7.8
part = (box(-side/2, 0, -side/2, side, ht, side)
        .union(cyl(spigot_d, spigot_l, (0, 0, 0), (0, -1, 0)))
        .cut(cyl(14, ht-6, (0, 6, 0), (0, 1, 0)))                       # post, M16
        .cut(cyl(10.02, ht-1, (30, 1, 0), (0, 1, 0)))                   # index pin
        .cut(box(25, 7, -5, side/2-25, 14, 10))                        # lever slot
        .cut(cyl(3, side, (38, 15.4, -side/2))))                       # lever pivot
for x in (-35, 35):
    for z in (-35, 35):
        part = (part.cut(cyl(8.5, ht, (x, 0, z), (0, 1, 0)))
                    .cut(cyl(14, 9, (x, ht-9, z), (0, 1, 0))))
