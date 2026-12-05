# Flanged bronze bush for the gearbox plates.
from lib.features import *

def make(d=15, length=10):
    return (cyl(d+7, length).union(cyl(d+11, 2, (0, 0, -2)))
            .cut(cyl(d+0.03, length+2.01, (0, 0, -2))))
variants = {"gearbox": (), "drive": (25, 12)}
part = make()
