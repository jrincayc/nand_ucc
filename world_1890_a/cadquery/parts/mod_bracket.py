# Bracket of the wrist roll drive: horizontal plate carrying the module and the pinion bush, vertical flange bolted to the +y side of the wrist arm foot.
# Frame: plate top z=0, plate z -12..0, x -40..40 (centred on the pinion shaft), y 0..95 from the foot face; flange y 0..12, z -12..48.
# Pinion shaft bush bore d22 at (0, 47.5). Four bolt holes d9 through the flange (x +-25, z 10 and 30).
from lib.features import *

part = box(-40, 0, -12, 80, 95, 12).union(box(-40, 0, -12, 80, 12, 60))
part = part.cut(cyl(22, 12, (0, 47.5, -12)))
for x in (-25, 25):
    for z in (10, 30):
        part = part.cut(cyl(9, 12, (x, 0, z), (0, 1, 0)))
