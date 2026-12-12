# Post for a belt-tension screw or rod. "pull": rod hole d17 (motor sled). "push": M12 tapped (drive plates).
# Axis of the screw along x at y=15, z=35; bench face y=0; bench bolts M12 at z=10 and 60.
from lib.features import *

def make(hole=17):
    p = box(0, 0, 0, 40, 60, 70).cut(cyl(hole, 40, (0, 15, 35), (1, 0, 0)))
    for z in (10, 60):
        p = p.cut(cyl(13, 60, (20, 0, z), (0, 1, 0)))
    return p
variants = {"pull": (17,), "push": (10.2,)}
part = make()
