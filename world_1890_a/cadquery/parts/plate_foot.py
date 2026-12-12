# Angle foot: screwed to a gear plate face (2 M8) and down to the bench (2 M8).
# Upright in z 0..10, base toward +z; bench face at y=0.
# Variant "slot": base widened to 90 with two slots along x (30.5 of travel) so the drive can slide to tension its belt.
from lib.features import *

def make(slot=False):
    part = box(-20, 0, 0, 40, 45, 10).union(box(-20, 0, 0, 40, 10, 35) if not slot else box(-45, 0, 0, 90, 10, 35))
    for y in (20, 36):
        part = part.cut(cyl(8.5, 10, (0, y, 0)))
    if slot:
        for a, b in ((-36.75, -6.25), (6.25, 36.75)):
            part = part.cut(cyl(8.5, 10, (a, 0, 22), (0, 1, 0))).cut(cyl(8.5, 10, (b, 0, 22), (0, 1, 0)))
            part = part.cut(box(a, 0, 22-4.25, b-a, 10, 8.5))
    else:
        for x in (-10, 10):
            part = part.cut(cyl(8.5, 10, (x, 0, 22), (0, 1, 0)))
    return part
variants = {"slot": (True,)}
part = make()
