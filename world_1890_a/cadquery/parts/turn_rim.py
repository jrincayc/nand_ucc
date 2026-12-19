# Phosphor-bronze worm wheel rim of the turntable, axis z: 90 teeth, transverse module 2.5, helix 18.4 degrees (right hand), 30 wide, bore 200
# (shrunk on the d200 table disc and pinned). Modelled as the helical gear; the throat is made by the hob's own cut and is not drawn.
from lib.features import *

from lib.gear import helical
part = helical(2.5, 90, 30, 18.4).cut(cyl(200, 30))

for _x, _y in ((92.388, 38.268), (-38.268, 92.388), (-92.388, -38.268), (38.268, -92.388)):   # dowel holes d6 across the joint (step 101)
    part = part.cut(cyl(6, 30, (_x, _y, 0)))

part = part.cut(cyl(6, 6, (-105, 0, 24)))     # hole for the home pin (step 107): blind d6 x 6 from the top at r 105, angle 180
