from lib.features import *
# bolts to the front face of the front bearing block (z=29) and reaches over the flange
x0, x1 = 49, 59
part = (box(x0, -15, 8.5, x1-x0, 30, 20.5)
        .cut(cyl(12.05, x1-x0, (x0, 0, 16), (1, 0, 0))))
for y in (-10, 10):
    part = part.cut(cyl(5.5, 20.5, (54, y, 8.5)))
