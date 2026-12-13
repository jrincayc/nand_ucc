# Stock tension spring of the selector (spring steel wire d0.5, coil OD 3.6, two hooks): drawn as its envelope, a d3.6 cylinder of the body length along x; the hooks reach 2 mm beyond each end.
from lib.features import *

variants = {"lever": (20,), "pawl": (24,), "detent": (22,)}
def make(l):
    return cyl(3.6, l, (0, 0, 0), (1, 0, 0))
part = make(20)
