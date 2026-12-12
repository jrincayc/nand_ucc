# Worm shaft of the turntable drive, axis z. d15 journals, collars (d24 = worm root) z 15..75, the 4-start worm lies on z 25..65.
# The thread is called out in the specification and not modelled: the drawn body is the root cylinder d24 (thread od 35).
# Keyseat 4 x 2.5 on z 89..100 for the coupling.
from lib.features import *

part = cyl(15, 100).union(cyl(24, 60, (0, 0, 15))).cut(keyseat(15, 4, 2.5, 89, 11))
