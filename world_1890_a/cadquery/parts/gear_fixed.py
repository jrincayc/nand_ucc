# Keyed spur gear, module 1.5.
from lib.features import *

from lib.gear import spur
m, width = 1.5, 12
def make(z, bore=15.02, key=4, m=m, width=width):
    return (spur(m, z, width).cut(cyl(bore, width))
            .cut(box(bore/2-1, -key/2, 0, 1+key/2, key, width)))
variants = {"spindle": (40, 35.02, 5), "input": (40,), "a63": (63,), "a54": (54,), "a77": (77,),
            "b48": (48,), "b32": (32,),
            "sleeve": (28, 24.02, 4), "sleeve_pinion": (36, 10.02, 3),
            "d48": (48, 25.02, 6, 2, 20), "d24": (24, 25.02, 6, 2, 20),
            "drv_pinion": (16, 10.02, 3), "drv2_wheel": (54, 24.02, 6), "drv2_pinion": (22, 10.02, 3),
            "tt_pinion": (18, 15.02, 4, 2.5, 30),
            "bm20": (20, 10.02, 3, 2, 12), "bm35": (35, 10.02, 3, 2, 12), "roll_pinion": (16, 15.02, 4, 2.5, 26)}
part = make(*variants["input"])
