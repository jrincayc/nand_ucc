# Pinion on the half-nut rod: 16 teeth, module 1, width 5; neck d14 (z 5..12) in the carrier slot; head d18 (z 12..19). Bore d8.2 with the rod's 7.2 flat (D bore, flat at 3.6 from the axis, drawn 2026-12-14).
from lib.features import *
from lib.gear import spur
part = spur(1, 16, 5).union(cyl(14, 7, (0, 0, 5))).union(cyl(18, 7, (0, 0, 12))).cut(cyl(8.2, 19).cut(box(3.6, -5, 0, 2, 10, 19)))
