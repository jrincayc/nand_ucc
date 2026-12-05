from lib.holder import *
depth, bit, relief = 16, 10, 4                       # bit top at centre height y=60
part = blank(depth, -30, 44).cut(box(face-depth, 60-bit, -30, bit, bit, 74))
part = part.cut(box(face-depth, 46, -30, relief, 30.02, 74))   # clears the tail quill
for z in (15, 34):
    part = part.cut(cyl(5, 16, (face-depth+7.5, 76, z), (0, -1, 0)))
