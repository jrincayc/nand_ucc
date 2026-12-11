# Frame of the turntable drive: bolts on the arm base's +x spoke, carries the pinion shaft in two bushes and the axis module.
# Frame: z=0 at the arm base underside (as the arm base), pinion shaft at x=135, y=0. Plate on the spoke top (z 30..42), lower
# bush block (z 42..59.5, under the table), post at x 270..300 and a top arm (z 150..162) carrying the upper bush.
from lib.features import *

part = (box(120, -50, 30, 180, 100, 12)
        .union(box(120, -15, 42, 30, 30, 17.5))
        .union(box(270, -30, 42, 30, 60, 120))
        .union(box(120, -17, 150, 180, 34, 12)))
part = part.cut(cyl(22, 17.5, (135, 0, 42))).cut(cyl(22, 12, (135, 0, 150)))
for x in (160, 255):
    for y in (-22, 22):
        part = part.cut(cyl(10.5, 12, (x, y, 30)))
