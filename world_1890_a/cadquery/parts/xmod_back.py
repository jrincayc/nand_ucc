# Back plate of the cross slide module's support (README step 87), pre-shift y: steel x -347..-339, y -76..-40 (final -96..-60), z -89.5..48; fixed to the end of the arm by two M5 along x (drawn since step 99) and to the module's -x end face by two M5 at z +-25, y -58 (final -78). The module (final x -339..-214) hangs on it.
from lib.features import *
part = box(-347, -76, -89.5, 8, 36, 137.5)
for z in (-25, 25):
    part = part.cut(cyl(5.5, 8, (-347, -58, z), (1, 0, 0)))
for y in (-66, -50):                  # two d5.5 holes for the M5 screws into the arm end (step 99), at the arm's z
    part = part.cut(cyl(5.5, 8, (-347, y, -84.5), (1, 0, 0)))
