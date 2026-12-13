from lib.features import *
# hangs between the bars; screw axis at y=-140; z centred on the saddle
half_x, half_z, ya = 26, 30, -140
part = (box(-half_x, -158, -half_z, 2*half_x, 58, 2*half_z)
        .union(cyl(23, 5, (0, ya, half_z)))                                # cam ring pilot
        .cut(box(-half_x, -153, -25.05, 2*half_x, 26, 50.1))               # half-nut slide
        .cut(cyl(21, 2*half_z+5, (0, ya, -half_z))))
for x in (-20.5, 13):
    part = part.cut(box(x, ya-2.05, 25, 7.5, 4.1, 5.01))                   # cam pins
for x in (-18, 18):
    for z in (-22, 22):
        part = part.cut(cyl(5, 18, (x, -100, z), (0, -1, 0)))
part = part.cut(cyl(8.6, 2*half_z, (28.095, -153.1, -half_z)))     # half-nut rod passes the corner
for x in (13.5, 22.5):
    part = part.cut(cyl(3.3, 8, (x, -111, half_z-8)))                       # M4 tapped, half-nut carrier
