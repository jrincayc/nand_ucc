# Stock compression spring of the turret lift: wire d1, outer d8.6, 6 active coils (8 in all, solid 8), rate 3.8 N/mm, FREE length 20.2 (README step 73; it was drawn with a free length of 16.2, which would not hold the body up): 16.2 with the turret lifted (4 mm compressed, 15 N each), 12 when clamped (31 N each). Drawn as its envelope (a d8.6 cylinder along y).
from lib.features import *
def make(l):
    return cyl(8.6, l, (0, 0, 0), (0, 1, 0))
variants = {"free": (16.2,)}
part = make(16.2)
