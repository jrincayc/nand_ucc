# Headstock centre in the spindle bore; point toward -z.
from lib.features import *

part = cyl(25.98, 40).union(cyl(30, 3.01, (0, 0, -3))).union(
    cq.Workplane().add(cq.Solid.makeCone(15, 0, 15*3**0.5, cq.Vector(0, 0, -3), cq.Vector(0, 0, -1))))
