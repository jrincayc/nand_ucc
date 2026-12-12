# Phosphor-bronze worm wheel rim of the turntable, axis z: 90 teeth, transverse module 2.5, helix 18.4 degrees (right hand), 30 wide, bore 200
# (shrunk on the d200 table disc and pinned). Modelled as the helical gear; the throat is made by the hob's own cut and is not drawn.
from lib.features import *

from lib.gear import helical
part = helical(2.5, 90, 30, 18.4).cut(cyl(200, 30))
