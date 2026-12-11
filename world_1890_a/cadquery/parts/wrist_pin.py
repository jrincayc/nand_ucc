# Roll pin of the wrist: flange under the foot (bolts to the head), journal in the bush, d30 end carrying the collector stack and nut.
# Centre bore d10 for the tool wires, four radial d5 holes to the rings. z=0 on the flange underside.
from lib.features import *

r = 35*math.sqrt(0.5)
part = turned([(100, 15), (40, 40), (30, 56)])
for x in (-r, r):
    for y in (-r, r):
        part = part.cut(cyl(13, 15, (x, y, 0)))
part = part.cut(cyl(10, 94, (0, 0, 0)))
for k, d in enumerate(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))):
    part = part.cut(cyl(5, 15, (0, 0, 63+9*k), d))
