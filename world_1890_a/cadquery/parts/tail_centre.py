# Dead centre for the quill; shank z<0, 60 degree point.
from lib.features import *

tip = 3+8*3**0.5
part = turned([(12, 25)]).translate((0, 0, -25)).union(cyl(16, 3.01)).union(
    cq.Workplane().add(cq.Solid.makeCone(8, 0, tip-3, cq.Vector(0, 0, 3), cq.Vector(0, 0, 1))))
