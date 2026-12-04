# Pad cover with end lug for the adjusting screw. Radial along +x, frame axis frame.
from lib.features import *

part = box(84, -14, -10, 31, 28, 6).union(box(108, -5.9, -22, 7, 11.8, 12.01))
for r in (92, 108):
    for s in (-10, 10):
        part = part.cut(cyl(5.5, 6, (r, s, -10)))
part = part.cut(cyl(6.75, 7, (108, 0, -16), (1, 0, 0)))
