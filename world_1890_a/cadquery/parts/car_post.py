# Post between a tie of the rail car and the dock plate: d40 x 35, spigot d12 x 28 at each end.
# Frame: body z 0..35, spigots z -28..0 (into the tie) and 35..63 (through the dock plate, nut on the thread above).
from lib.features import *

part = cyl(40, 35).union(cyl(12, 28, (0, 0, -28))).union(cyl(12, 28, (0, 0, 35)))
