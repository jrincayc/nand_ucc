# Clamp bar under a way bar; also used by the steady rest. Mirrored for the rear.
from lib.features import *

part = box(55, -212, 0, 33, 12, 40).cut(cyl(8.5, 12, (79, -212, 20), (0, 1, 0)))
