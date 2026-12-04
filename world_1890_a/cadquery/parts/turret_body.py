from lib.features import *
side, y0, y1 = 80, 22, 64
part = (box(-side/2, y0, -side/2, side, y1-y0, side)
        .cut(cyl(20.02, y1-y0, (0, y0, 0), (0, 1, 0))))
face = (box(-side/2, 46, -side/2, 3, 10, side))                         # tongue groove
for z in (-22, 22):
    face = face.union(cyl(6.75, 15, (-side/2, 38, z), (1, 0, 0)))       # holder M8
for k in range(4):
    part = (part.cut(face.rotate((0, 0, 0), (0, 1, 0), 90*k))
                .cut(cyl(14, 10, (30, y0, 0), (0, 1, 0)).rotate((0, 0, 0), (0, 1, 0), 90*k)))
