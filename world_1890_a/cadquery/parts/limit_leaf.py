# Contact leaf of the home contact: 0.5 mm spring bronze strip 8 wide, bent: foot against the collar (r 13..13.5, z 2..22) and an inward tab (z 22..22.5, 6 long) the fork block presses. Envelope of the bent strip; plan = cut and bend by hand, M3 hole d3.2.
from lib.features import *
part = (box(13, -4, 2, 0.5, 8, 20.5).union(box(7.5, -4, 22, 6, 8, 0.5))
        .cut(cyl(3.2, 2, (12.5, 0, 6), (1, 0, 0))))
