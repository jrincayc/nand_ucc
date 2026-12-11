# Headed stud the arm's latch pulls on (dock, tailstock base, steady frame). z=0 on the plate face.
from lib.features import *

def make(spigot=35, neck=40):
    return (turned([(16, spigot), (20, neck), (32, 10)]).translate((0, 0, -spigot))
            .faces(">Z").edges().chamfer(4))                   # lead-in for the latch
variants = {"dock": (35, 60), "frame": (), "base": (20,), "tool": (15, 60)}      # dock: head underside 60 above the plate
part = make()
