from lib.features import *
# x = cross travel, y = along bed, z = up
length, wid, ht = 220, 140, 36
dt_w, dt_d, dt_ang = 70, 12, 60
gib_t = 6
nut_w, nut_d = 30, 10
spigot_d, spigot_depth = 25, 8
turret_sq = 70
turret_x, turret_y = 176, -27
nut_pitch = 48

part = (box(0, -wid/2, 0, length, wid, ht)
        .cut(dovetail_slot(dt_w, dt_d, dt_ang, length))
        .cut(dovetail_slot(dt_w, dt_d, dt_ang, length, gib_t))
        .cut(box(0, -nut_w/2, dt_d, length, nut_w, nut_d))
        .cut(cyl(spigot_d, spigot_depth, (turret_x, turret_y, ht-spigot_depth))))
for i in (-1, 1):
    for j in (-1, 1):                                    # turret M8
        part = part.cut(cyl(6.75, 12, (turret_x+i*turret_sq/2, turret_y+j*turret_sq/2, ht-12)))
for i in (-1, 1):                                        # feed nut M6, counterbored
    x = length/2+i*nut_pitch/2
    part = part.cut(cyl(6.5, ht, (x, 0, 0))).cut(cyl(11, 7, (x, 0, ht-7)))
for k in range(4):                                       # gib screws M5
    part = part.cut(cyl(4.2, wid/2-dt_w/2-5, (25+k*56.67, wid/2, dt_d/2), (0, -1, 0)))
for j in (-1, 1):                                        # end brackets and wipers M5
    part = (part.cut(cyl(4.2, 12, (0, j*55, 24), (1, 0, 0)))
                .cut(cyl(4.2, 12, (length, j*55, 24), (-1, 0, 0))))
