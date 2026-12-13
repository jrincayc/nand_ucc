# Detent pawl of the selector: 4 thick (z 24..28), pivots on a post, tip rests in a notch of the wheel and holds the step against back-slip (a spring hooked in the d4.1 hole at (4, 8) presses it in).
# Origin: pivot (d6.2); tip at (11.53, 22.01) from the pivot.
from lib.features import *

OUT = [(4.429, -2.32), (-4.429, 2.32), (10.2, 22.702), (12.858, 21.31)]
part = cq.Workplane().polyline(OUT).close().extrude(4).cut(cyl(6.2, 4)).cut(cyl(4.1, 4, (4, 8, 0)))
