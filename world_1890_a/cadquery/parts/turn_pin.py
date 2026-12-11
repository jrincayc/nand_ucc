# Pivot pin of the arm's turntable: flange bolted to the deck, journal in the table, M36 end for the preload nut, d30 end above it carrying the collector stack and its nut.
# z=0 on the flange underside.
from lib.features import *

r = 30*math.sqrt(0.5)
part = turned([(90, 12), (60, 18.5), (36, 40), (30, 56)])
for x in (-r, r):
    for y in (-r, r):
        part = part.cut(cyl(13, 12, (x, y, 0)))
part = part.cut(cyl(10, 109, (0, 0, 0)))                       # centre bore for the supply wires
for k, d in enumerate(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))):
    part = part.cut(cyl(5, 15, (0, 0, 78.5+9*k), d))            # to the four collector rings
