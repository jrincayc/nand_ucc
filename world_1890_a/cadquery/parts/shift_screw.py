# Shift screw: d8 tip in the far plate, d12 thread (Tr12 x 3 per specification), coupling boss bored for the module's d15 shaft. z=0 at the tip.
from lib.features import *

def make(length):
    p = turned([(8, 8), (12, length-8-28), (24, 28)])
    return p.cut(cyl(15.02, 25, (0, 0, length-25))).cut(cyl(3.02, 30, (0, 0, length-12), (1, 0, 0)).translate((-15, 0, 0)))
variants = {"ab": (234,), "s": (206,)}
part = make(234)
