# Clamp nut of the turret with teeth: module 1.5, 26 teeth, 12 wide, M16 thread. Axis z, z 0..12. The old slotted nut (turret_nut) remains as the bridge lock nut.
from lib.features import *
from lib.gear import spur
part = spur(1.5, 26, 12).cut(cyl(16, 12))
