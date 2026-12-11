# Flat rest, same seating height as the cones. z=0 on the plate face.
import math
from lib.features import *

def make(d=20, height=23.46, spigot=10, grip=12):
    return turned([(spigot, grip), (d, height)]).translate((0, 0, -grip))
variants = {"station": (), "dock": (30, 30.196, 16, 15), "tool": (20, 30.196, 16, 15)}   # height: body + (d - hole)/2 * cot 30; arm holes d24
part = make()
