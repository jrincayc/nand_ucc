# Moving contact of the economiser contactor (README step 83): bronze leaf x 62..88, z 13.5..18.5, y 62..62.25 (0.25 mm), root clamped on the base shelf at x 84..88; carbon button d5 x 2 on top at x 64 (y 62.25..64.25).
from lib.features import *
part = box(62, 62, 13.5, 26, 0.25, 5).union(cyl(5, 2, (64, 62.25, 16), (0, 1, 0)))
