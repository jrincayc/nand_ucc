from lib.holder import *
depth, bit = 16, 10                       # bit top at centre height y=60
part = blank(depth, -30, 44).cut(box(face-depth, 60-bit, -30, bit, bit, 74))
for z in (5, 32):
    part = part.cut(cyl(5, 16, (face-depth+5, 76, z), (0, -1, 0)))
