# Hob for the worm wheel rim, axis z: d36 x 40, bore 16.02 keyed 4, 4 axial gashes (3 wide, 6 deep). The 4-start thread (lead 31.416, od 36, root 24,
# same as the worm but 1 mm larger in od) is in the specification and not modelled; the drawn body is the d24 root cylinder inside the gashed d36 blank.
from lib.features import *

part = cyl(36, 40).cut(cyl(16.02, 40)).cut(box(-2, 8, 0, 4, 2, 40))
part = (part.cut(box(12, -1.5, 0, 6, 3, 40)).cut(box(-18, -1.5, 0, 6, 3, 40))
        .cut(box(-1.5, 12, 0, 3, 6, 40)).cut(box(-1.5, -18, 0, 3, 6, 40)))
