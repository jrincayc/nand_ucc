# Keyed spur gear, module 1.5.
from lib.features import *

from lib.gear import spur
m, width = 1.5, 12
def make(z, bore=15.02, key=4):
    return (spur(m, z, width).cut(cyl(bore, width))
            .cut(box(bore/2-1, -key/2, 0, 1+key/2, key, width)))
variants = {"spindle": (40, 35.02, 5), "input": (40,), "a63": (63,), "a54": (54,), "a77": (77,),
            "b48": (48,), "b32": (32,)}
part = make(*variants["input"])
