# Roll pin of the wrist: flange under the foot (bolts to the head), journal in the bush, M30 end and nut above.
from lib.features import *

r = 35*math.sqrt(0.5)
part = turned([(100, 15), (40, 40), (30, 35)])
for x in (-r, r):
    for y in (-r, r):
        part = part.cut(cyl(13, 15, (x, y, 0)))
