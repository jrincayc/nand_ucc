# Pivot pin of the arm's turntable: flange bolted to the deck, journal in the table, M36 end for the preload nut.
# z=0 on the flange underside.
from lib.features import *

r = 30*math.sqrt(0.5)
part = turned([(90, 12), (60, 18.5), (36, 40)])
for x in (-r, r):
    for y in (-r, r):
        part = part.cut(cyl(13, 12, (x, y, 0)))
