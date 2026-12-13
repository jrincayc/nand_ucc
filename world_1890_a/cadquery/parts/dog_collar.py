# Sliding double dog collar (K) of the lead screw drive: d40 x 32, keyed on the output shaft. Two 15 wide slots (z 0..8 and z 24..32) take the 14 wide lugs of the drive sleeve and of the dog hub; the fork rides in the groove d34 (z 13..19).
from lib.features import *
groove = cyl(42, 6, (0, 0, 13)).cut(cyl(34, 6, (0, 0, 13)))
part = (cyl(40, 32).cut(cyl(15.02, 32)).cut(box(15.02/2-1, -2, 0, 3, 4, 32))
        .cut(groove).cut(box(-21, -7.5, 0, 42, 15, 8)).cut(box(-21, -7.5, 24, 42, 15, 8)))
