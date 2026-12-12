# Hold-down bar across the top of the motor; two M16 studs into the V block.
from lib.features import *

part = box(-170, 0, 0, 340, 22, 45)
for x in (-150, 150):
    part = part.cut(cyl(17, 22, (x, 0, 22.5), (0, 1, 0)))
