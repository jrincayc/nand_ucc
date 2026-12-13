# Carrier of the half-nut pinion, bolted to the apron's +z face (two M4, tapped in the apron). Frame: lathe x, y before the 20 mm centre-height shift;
# z is the apron's local z, apron face at 30. Plate z 35.5..41.5 clears the cam ring (to 35); the ears z 30..41.5 sit on the apron face.
# Saddle limits: nothing above y -105 for x < 28, nothing above -116 beyond; lead screw r10 about (0, -140).
from lib.features import *
part = box(11, -117.5, 30, 16, 11.5, 11.5).union(box(11, -165, 35.5, 27, 48, 6))
part = part.cut(box(21.0, -166, 30, 14.19, 12.9, 12)).cut(cyl(14.19, 11.5, (28.095, -153.1, 30)))      # U slot for the neck, open downward
for x in (13.5, 22.5):
    part = part.cut(cyl(4.5, 11.5, (x, -111, 30)))
