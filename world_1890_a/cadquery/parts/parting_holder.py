from lib.holder import *
depth, blade_t, blade_h, z_blade = 20, 3, 16, 30
part = blank(depth).cut(box(face-depth, 60-blade_h, z_blade, depth, blade_h+16, blade_t))
for x in (face-14, face-5):
    part = part.cut(cyl(4.2, 8, (x, 54, 40), (0, 0, -1)))
