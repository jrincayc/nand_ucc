# Quill, front end at z=160.
from lib.features import *

part = (cyl(22, 160)
        .cut(cyl(16.02, 30))                                     # nut seat
        .cut(cyl(13.5, 100.01, (0, 0, 29.99)))
        .cut(cyl(12.02, 25, (0, 0, 135)))                        # centre seat
        .cut(box(-2.05, 9, 13, 4.1, 3, 64)))                     # key slot
