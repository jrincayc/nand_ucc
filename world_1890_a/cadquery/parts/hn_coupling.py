# Pinned sleeve between the axis module shaft (d15) and the half-nut rod (d8): z 0..36, OD 24; pin holes d3 across each end.
from lib.features import *
part = (cyl(24, 36).cut(cyl(15.02, 20)).cut(cyl(8.02, 18, (0, 0, 18)))
        .cut(cyl(3, 24, (0, -12, 10), (0, 1, 0))).cut(cyl(3, 24, (-12, 0, 27), (1, 0, 0))))
