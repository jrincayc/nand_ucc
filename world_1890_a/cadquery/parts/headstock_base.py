from lib.features import *
# top face at y=-100 relative to the spindle axis
wid, thick, z0, length, drop = 140, 20, 24, 245, 100
part = box(-wid/2, -drop-thick, z0, wid, thick, length)
for z, l in ((29, 65), (215, 43)):                                      # bearing blocks
    for x in (-45, 45):
        for dz in (12, l-12):
            part = part.cut(cyl(11, thick, (x, -drop-thick, z+dz), (0, 1, 0)))
            part = part.cut(cyl(18, 11, (x, -drop-thick, z+dz), (0, 1, 0)))
for x in (-60, 60):                                                     # to bed
    for z in (110, 200):
        part = part.cut(cyl(11, thick, (x, -drop-thick, z), (0, 1, 0)))
