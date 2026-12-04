# Quill screw: drive end, thrust collar, thread. z as in the tailstock body.
from lib.features import *

part = (cyl(8, 32.01, (0, 0, -122))
        .union(cyl(16, 4, (0, 0, -90)))
        .union(trap_thread(12, 3, 1.75, 166).translate((0, 0, -86))))
