# Drive sleeve (S) of the lead screw drive, free on the output shaft: worm wheel (module 1.5, 22 teeth, 12 wide, z 0..12), journal d30 (z 12..38) in the pedestal bracket, head d40 (z 38..46) with two 14 wide lugs (the bore d15.02 splits the lug bar in two).
from lib.features import *
from lib.gear import spur
p = spur(1.5, 22, 12).union(cyl(30, 26, (0, 0, 12))).union(cyl(40, 8, (0, 0, 38)))
part = (p.cut(cyl(15.02, 46)).cut(box(-21, 7, 38, 42, 14, 8)).cut(box(-21, -21, 38, 42, 14, 8)))
