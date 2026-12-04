from lib.features import *
# axis +x; Tr12x3 between the saddle brackets (thread per specification)
part = (cyl(8, 12.1, (-112, 0, 0), (1, 0, 0))
        .union(cyl(12, 199.8, (-99.9, 0, 0), (1, 0, 0)))
        .union(cyl(8, 31, (99.9, 0, 0), (1, 0, 0)))
        .cut(box(118, -1.5, 2.5, 13, 3, 3)))
