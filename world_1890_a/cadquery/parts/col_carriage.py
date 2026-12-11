# Lift carriage: slides on the two rods, hangs on the screw nut. Bottom z=0; boom bolts on the +x face.
from lib.features import *

part = box(-100, -135, 0, 80, 270, 200)
for y in (-80, 80):
    part = part.cut(cyl(60, 200, (-60, y, 0)))                 # bush bores
part = part.cut(cyl(40, 200, (-60, 0, 0)))                     # nut bore
for y in (-50, 50):
    for z in (60, 140):
        part = part.cut(cyl(10.2, 20, (-40, y, z), (1, 0, 0))) # M12 for the boom bracket
for z in (90, 110):
    part = part.cut(cyl(6.8, 15, (-58, 135, z), (0, -1, 0)))     # M8 for the conductor shoe
for y in (-40, -80, -120):
    part = part.cut(cyl(8, 6, (-26, y, 100), (1, 0, 0)))      # spigots of the boom gear chain idler pins, +x face
