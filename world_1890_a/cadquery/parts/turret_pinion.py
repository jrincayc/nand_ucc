# Pinions of the two turret drives, keyed on the d15 output shaft of an axis module (z 0 at the module face, shaft end at z 25). The cap z 25..27 holds the pinion by an M5 screw into the shaft end (head in the counterbore).
# clamp: module 1.5, 16 teeth, 11 wide at z 20..31, hub d24. index: module 2, 19 teeth, 11 wide at z 31..42, hub d22.
from lib.features import *
from lib.gear import spur
def make(m, teeth, hub, gz, width):
    top = gz+width
    p = cyl(hub, gz).union(spur(m, teeth, width).translate((0, 0, gz)))
    p = p.cut(cyl(15.02, 25)).cut(box(15.02/2-1, -2, 0, 1+2, 4, 25))
    return p.cut(cyl(5.5, 2, (0, 0, 25))).cut(cyl(10, top-27, (0, 0, 27)))
variants = {"clamp": (1.5, 16, 24, 20, 11), "index": (2, 19, 22, 31, 11)}
part = make(*variants["clamp"])
