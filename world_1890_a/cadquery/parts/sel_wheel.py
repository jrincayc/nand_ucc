# Ratchet wheel of the selector: 12 teeth, tip r 20, root r 16, radial faces, 4 thick, bore d8 (pressed on the shaft). The teeth are mirrored: the wheel is driven counter-clockwise
# (+z seen from above) by a pawl resting in the notch just before each radial face, and it only ever steps on around (no return spring).
from lib.features import *
import math

def pts(n=12, rt=20, rr=16):
    p = []
    for k in range(n):
        a = 2*math.pi*k/n
        b = 2*math.pi*(k+1)/n
        p += [(rt*math.cos(a), -rt*math.sin(a)), (rr*math.cos(a), -rr*math.sin(a))]
    return p
part = cq.Workplane().polyline(pts()).close().extrude(4).cut(cyl(8, 4))
