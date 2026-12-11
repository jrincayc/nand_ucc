# Collector ring (brass): OD48 ID36 6 wide, radial terminal hole d3.3 (M4) at angle 0. Same ring at the wrist and the turntable.
from lib.features import *

part = cyl(48, 6).cut(cyl(36, 6)).cut(cyl(3.3, 6, (18, 0, 3), (1, 0, 0)))
