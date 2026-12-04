from lib.features import *
# against the +x saddle end face (x=100); mirrored for the other end
part = (box(100, -96, -30, 10, 20.01, 60)
        .union(box(100, -76, -14, 10, 21.5, 28))
        .cut(cyl(8.02, 10, (100, -63, 0), (1, 0, 0))))
for z in (-22, 22):
    part = part.cut(cyl(5.5, 10, (100, -88, z), (1, 0, 0)))
