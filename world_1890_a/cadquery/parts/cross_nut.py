from lib.features import *
# y relative to the spindle axis, x centred on the nut
length = 60
part = (box(-length/2, -72, -14.75, length, 17.95, 29.5)
        .cut(cyl(12.1, length, (-length/2, -63, 0), (1, 0, 0))))
for x in (-24, 24):
    part = part.cut(cyl(5, 10, (x, -54, 0), (0, -1, 0)))
