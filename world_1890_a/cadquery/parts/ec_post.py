# Fixed contact of the economiser contactor (README step 83): bronze strap x 62..94, y 72..75, z 13..19 on the base column (x 88..94, y up to 72); carbon button d5 x 5.75 hanging at x 64, y 66.25..72 (2.0 mm above the leaf button when open). Terminal: N lead at the strap's x 94 end.
from lib.features import *
part = box(62, 72, 13, 32, 3, 6).union(cyl(5, 5.75, (64, 66.25, 16), (0, 1, 0)))
