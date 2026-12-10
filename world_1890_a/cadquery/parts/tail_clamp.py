# Clamp bar under a way bar; the arm's driver tightens an M10 bolt into it. Mirrored for the rear.
# Steady rest: base is wider so the bolt clears its frame.
from lib.features import *

def make(x1=88, bolt=79):
    return box(55, -212, 0, x1-55, 12, 40).cut(cyl(8.5, 12, (bolt, -212, 20), (0, 1, 0)))
variants = {"tailstock": (), "steady": (135, 125)}
part = make()
