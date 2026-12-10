# Latch screw, axis +y: thread in the slide's nut block, collar on the pocket wall, stub for the drive.
from lib.features import *
# y=40..96 thread Tr12x3 (per specification); collar 96..100; shank in the bore; stub 140..165
part = (cyl(12, 56, (0, 40, 0), (0, 1, 0))
        .union(cyl(18, 4, (0, 96, 0), (0, 1, 0)))
        .union(cyl(12, 40, (0, 100, 0), (0, 1, 0)))
        .union(cyl(10, 25, (0, 140, 0), (0, 1, 0))))
