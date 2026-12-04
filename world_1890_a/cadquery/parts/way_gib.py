from lib.features import *
part = box(70.01, -140, -90, 5.97, 39.98, 180)
for z in (-70, 0, 70):
    part = part.cut(cyl(5, 2, (76, -120, z), (-1, 0, 0)))
