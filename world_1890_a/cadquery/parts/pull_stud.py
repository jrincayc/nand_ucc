# Headed stud the arm's latch pulls on (dock, tailstock base, steady frame). z=0 on the plate face.
from lib.features import *

def make(spigot=35):
    return (turned([(16, spigot), (20, 40), (32, 10)]).translate((0, 0, -spigot))
            .faces(">Z").edges().chamfer(4))                   # lead-in for the latch
variants = {"dock": (), "frame": (), "base": (20,)}
part = make()
