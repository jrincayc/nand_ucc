# Worm shaft of the turntable drive, axis z (130 long). d15 journals, collars (d24 = worm root) z 45..105, the 4-start worm lies on z 55..95.
# The thread is called out in the specification and not modelled: the drawn body is the root cylinder d24 (thread od 35).
# Keyseats 4 x 2.5: z 5..25 for the brake drum, z 119..130 for the coupling.
from lib.features import *

part = cyl(15, 130).union(cyl(24, 60, (0, 0, 45))).cut(keyseat(15, 4, 2.5, 5, 20)).cut(keyseat(15, 4, 2.5, 119, 11))
