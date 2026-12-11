# Front plate of the ram: spigot brazed into the tube, wrist arm bolts on the front face (x 0..20, spigot -15..0).
from lib.features import *

part = box(0, -70, -80, 20, 140, 160).union(cyl(120, 15, (-15, 0, 0), (1, 0, 0)))
for y in (-40, 40):
    for z in (-60, 60):
        part = part.cut(cyl(13, 20, (0, y, z), (1, 0, 0)))     # M12 into the wrist arm
part = part.cut(cyl(10, 35, (-15, 0, -40), (1, 0, 0)))                # wire hole to the wrist arm
