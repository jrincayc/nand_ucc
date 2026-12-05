# Headed stud the arm's latch pulls down on. z=0 on the plate face.
from lib.features import *

part = (turned([(16, 35), (20, 40), (32, 10)]).translate((0, 0, -35))
        .faces(">Z").edges().chamfer(4))                       # lead-in for the latch
