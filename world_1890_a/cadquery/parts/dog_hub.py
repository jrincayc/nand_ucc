# Dog hub (H) on the thread train shaft: d40 x 20, lugs 14 wide at z 0..8, pilot d10.05 (z 0..9) for the spigot of the output shaft, bore d15.02 (z 8..20) on the train shaft, cross-pinned (d4 at z 14).
from lib.features import *
part = (cyl(40, 20).cut(box(-21, 7, 0, 42, 14, 8)).cut(box(-21, -21, 0, 42, 14, 8))
        .cut(cyl(10.05, 9)).cut(cyl(15.02, 12, (0, 0, 8))).cut(cyl(4, 40, (-20, 0, 14), (1, 0, 0))))
