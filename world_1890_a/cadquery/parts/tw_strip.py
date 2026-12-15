# Terminal strip of the turret tower (README step 66), fibre, on an end face of the bridge (turret frame: strip on the +x face x 45..51; variant n is the mirror on the -x face).
# 120 long (z -90..30), 12 high (y 1..13), 6 thick; two M5 clearance holes at z -60 and 10 (screws into the bridge taps); six d4.5 holes for M4 brass terminal studs with two nuts each (not drawn), pitch 15 from z -80.
from lib.features import *
def make(sign=1):
    p = box(45, 1, -90, 6, 12, 120)
    for z in (-60, 10):
        p = p.cut(cyl(5.5, 6, (45, 7, z), (1, 0, 0)))
    for i in range(6):
        p = p.cut(cyl(4.5, 6, (45, 7, -80+15*i+ (0 if i < 3 else 0)), (1, 0, 0)))
    return p if sign > 0 else p.mirror("YZ")
variants = {"p": (1,), "n": (-1,)}
part = make()
