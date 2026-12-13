# Drive pawl of the selector: plate 4 thick (z 28..32) pinned on the lever end, with a tip block 4 thick below it (z 24..28) that enters the wheel's notch.
# The tip (x 10.55, y 3.5 from the rivet) pushes the radial face at r 19.0 Local frame: origin at the rivet hole (d4.1); z 0..4 is the tip block level, the plate z 4..8.
from lib.features import *

OUT = [(-5, -4), (6, -4), (10.55, 2.5), (10.55, 4.5), (6, 3), (-5, 4)]
part = cq.Workplane().polyline(OUT).close().extrude(4).translate((0, 0, 4)).cut(cyl(4.1, 4, (0, 0, 4))).cut(cyl(2.2, 4, (-3.5, -2, 4)))
part = part.union(box(8.55, 2.5, 0, 2, 2, 4))