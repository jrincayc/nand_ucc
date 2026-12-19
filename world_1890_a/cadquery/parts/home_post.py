# Post of the turntable home contact (README step 107), at angle 180 in the arm_dock frame (x radial, the rim tip r 115, deck top z 90, rim z 92..122):
# foot x 115..125, z 72..88 against the deck edge (two M6 radial, d6.5, taps in the deck not drawn); post x 117..125 up to z 140 (2 mm off the rim teeth);
# arm x 101..125, z 132..140 over the rim top, 1 mm outside the drum wall (r 100). The fibre strip and leaf hang under the arm at z 130.5..132 and 130..130.5, over the pin (r 102..108).
from lib.features import *

part = (box(115, -12, 72, 10, 24, 16).union(box(117, -12, 88, 8, 24, 52)).union(box(101, -12, 132, 24, 24, 8)))
for y in (-6, 6):
    part = part.cut(cyl(6.5, 10, (115, y, 80), (1, 0, 0)))
