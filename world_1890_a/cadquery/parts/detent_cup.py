# Coil cup of the chuck detent, soft iron. Local z along the plunger axis, z 0 on the face of the bracket.
# Flange d92 x 11 (bore d12.2, pole bore d14 inside, two M5 clearance holes at y +-38), tube od 82 / id 71 from z 11 to 41, open at the outer end.
# Coil bore d40 / od 70 x 30 (z 11..41): 960 turns of d0.73 (section 15 x 30), about 4 A for at most 60 s.
# The armature disc (d40) lies against the pole face at z 11 when the coil pulls (plunger in the notch); the spring pushes it back to z 19.
from lib.features import *
part = (cyl(92, 11).union(cyl(82, 30, (0, 0, 11)))
        .cut(cyl(71, 30, (0, 0, 11))).cut(cyl(12.2, 11)).cut(cyl(26, 4, (0, 0, 7)))
        .cut(cyl(5.5, 11, (0, -38, 0))).cut(cyl(5.5, 11, (0, 38, 0))))
