# Stock compression spring of the turret lift: wire d1, outer d8.6, free length 16.2 (12 when the turret is clamped), drawn as its envelope (a d8.6 cylinder along y).
from lib.features import *
def make(l):
    return cyl(8.6, l, (0, 0, 0), (0, 1, 0))
variants = {"free": (16.2,)}
part = make(16.2)
