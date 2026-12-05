# Spur gear running on its shaft; pin holes take the clutch drive. The idler has none.
from lib.features import *

from lib.gear import spur
m, width = 1.5, 12
def make(z, pins=True, bore=15.04, m=m, width=width):
    p = spur(m, z, width).cut(cyl(bore, width))
    if pins:
        p = p.cut(pcd_holes(3, 40, 4.02, width, 0))
    return p
variants = {"idler": (30, False), "a63": (63,), "a72": (72,), "a49": (49,), "b48": (48,), "b64": (64,),
            "d48": (48, True, 25.04, 2, 20), "d72": (72, True, 25.04, 2, 20)}
part = make(*variants["a63"])
