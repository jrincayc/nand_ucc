# Fibre base of the economiser contactor (README step 83), head frame: plate x 61..94, y 52..60, z 6..26 on the cap; column x 88..94, y 60..72 (carries the fixed-contact strap); shelf x 84..88, y 60..62 (leaf root). M4 holes at x 62 and 78 with d8 x 4 counterbores; d3.2 rod hole at x 70; all at z 16.
from lib.features import *
part = (box(61, 52, 6, 33, 8, 20).union(box(88, 60, 11, 6, 12, 10)).union(box(84, 60, 11, 4, 2, 10)))
for x in (62, 78):
    part = part.cut(cyl(4.5, 8, (x, 52, 16), (0, 1, 0))).cut(cyl(8, 4, (x, 56, 16), (0, 1, 0)))
part = part.cut(cyl(3.2, 8, (70, 52, 16), (0, 1, 0)))
