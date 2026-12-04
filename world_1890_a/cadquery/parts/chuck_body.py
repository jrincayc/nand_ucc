from lib.features import *
# z 18..50 in the chuck frame; T grooves at 90, 210, 330 degrees
od, z0, z1, cavity_d, cavity_l, bore = 160, 18, 50, 125, 14, 28
worm_r, worm_z = 68, 25
part = (cyl(od, z1-z0, (0, 0, z0)).cut(cyl(cavity_d, cavity_l, (0, 0, z0)))
        .cut(cyl(bore, z1-z0, (0, 0, z0)))
        .cut(cyl(20.5, 30.4, (-15.2, worm_r, worm_z), (1, 0, 0)))
        .cut(box(-15.2, worm_r-10.25, z0, 30.4, 20.5, worm_z-z0))        # worm entry
        .cut(cyl(12.05, 60, (-75.2, worm_r, worm_z), (1, 0, 0)))          # worm bushes
        .cut(cyl(12.05, 60, (15.2, worm_r, worm_z), (1, 0, 0))))
groove = (box(0, -10.02, 44, od, 20.04, 6)
          .union(box(0, -14.02, 38, od, 28.04, 6.02))
          .union(box(20.8, -5.2, z0+cavity_l, 34.4, 10.4, 6.01)))
for a in (90, 210, 330):
    part = part.cut(groove.rotate((0, 0, 0), (0, 0, 1), a))
for a in (0, 180, 240, 300):
    part = part.cut(cyl(5, 20, (72, 0, z0)).rotate((0, 0, 0), (0, 0, 1), a))
