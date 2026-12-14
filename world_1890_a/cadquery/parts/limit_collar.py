# Home contact of a shifter: a vulcanised fibre collar d26 x 10 clamped on the guide rod (set screw M4 on the rod side), carrying a spring bronze leaf (limit_leaf) on an M3 screw.
# The fork block touches the leaf's tab at the home end of its travel and closes the circuit to the grounded frame. Local frame: rod axis on z, collar z 0..10.
from lib.features import *
part = (cyl(26, 10).cut(cyl(10.02, 10))
        .cut(cyl(4.2, 13, (0, 0, 5), (1, 0, 0)))                    # M4 set screw
        .cut(cyl(2.5, 6, (13, 0, 4), (-1, 0, 0))))                  # M3 for the leaf, radial
