# Plate of the two-speed spindle drive, in lathe x, y. Two used, alike.
from lib.features import *

t = 12
J, C = (300, -100), (396, -100)                  # jackshaft, countershaft
ties = [(225, -60), (230, -225), (450, -225)]
feet = [(300, -220), (300, -204), (396, -220), (396, -204)]
part = box(215, -240, 0, 250, 190, t)
for x, y in (J, C):
    part = part.cut(cyl(32.02, t, (x, y, 0)))
for x, y in ties+feet:
    part = part.cut(cyl(8.5, t, (x, y, 0)))
