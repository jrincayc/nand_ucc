# Brush head of the chip brush (README step 57): steel base 90 x 70 x 6 with two d10.5 holes, and a wire-set tuft block of stock hog bristle (envelope 90 x 70 x 50, tips 2 mm past the
# bench at the lowest the wrist can reach, so the bristles bend 2 mm). Frame as brush_body: base top at z -100, tips at z -156.
from lib.features import *

part = box(-60, -35, -106, 90, 70, 6).union(box(-60, -35, -156, 90, 70, 50))
for x in (-40, 10):
    part = part.cut(cyl(10.5, 6, (x, 0, -106)))
