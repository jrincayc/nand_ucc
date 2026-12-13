# Dowel pin d4, bought rod faced to length: 10 (index ring to body, 6 in the body) or 6 (post collar to bridge).
from lib.features import *
variants = {"ring": (4, 10), "bridge": (4, 6)}
def make(d, l):
    return cyl(d, l)
part = make(4, 10)
