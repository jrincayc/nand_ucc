# Home contact bracket of the lead screw selector: a 4 mm steel plate 16 x 22 bolted to the inner face of the rear way bar by two M4, with a 11 x 6 arm that carries a limit_leaf (hung tab down).
# Local frame: bar face at x 0 (plate x 0..4), plate z 0..22, arm x 4..15, z 16..22, y -8..8.
from lib.features import *
part = (box(0, -8, 0, 4, 16, 22).union(box(4, -8, 16, 11, 16, 6))
        .cut(cyl(4.2, 4, (0, 0, 5), (1, 0, 0))).cut(cyl(4.2, 4, (0, 0, 12), (1, 0, 0))))
