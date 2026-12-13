# Shift fork with its nut boss. Local frame: groove centre at the origin, shoe plane z=0 (+-3.8), screw at (ls, 0), guide rod at (ls, gdy).
# The C opens toward -x; the fork is slid on sideways at assembly. Thread of the screw is by specification (plain d12 bore here).
from lib.features import *

def make(ls, gdy, hole, ring, thick=7.6):
    p = cyl(ring, thick, (0, 0, -thick/2)).union(box(0, -10, -thick/2, ls, 20, thick))
    lo, hi = min(-12, gdy-12), max(12, gdy+12)
    p = p.union(box(ls-12, lo, -12, 24, hi-lo, 24))
    p = p.cut(cyl(hole, thick+1, (0, 0, -thick/2-0.5))).cut(box(-ring, -hole/2, -thick/2-0.5, ring, hole, thick+1))
    return p.cut(cyl(12.2, 24, (ls, 0, -12))).cut(cyl(10.2, 24, (ls, gdy, -12)))
# groove d24 (clusters a, b) or d40 (cluster s)
variants = {"a": (68, -30, 24.4, 42), "b": (64, -30, 24.4, 42), "s": (98.6, -30, 40.4, 58)}
part = make(*variants["a"])
