# Fibre cap of the economiser brush holder: plate x 60..80, z 10..22, y 46..52 on the bracket's +y side face; boss d7.3 x 6 (y 40..46) into the sleeve seats the spring; d3.2 hole for the trip rod (README step 83); two M4 clearance holes at x 62 and 78, z 16.
from lib.features import *
part = (box(60, 46, 10, 20, 6, 12).union(cyl(7.3, 6, (70, 40, 16), (0, 1, 0)))
        .cut(cyl(3.2, 12, (70, 40, 16), (0, 1, 0)))
        .cut(cyl(4.5, 6, (62, 46, 16), (0, 1, 0))).cut(cyl(4.5, 6, (78, 46, 16), (0, 1, 0))))
