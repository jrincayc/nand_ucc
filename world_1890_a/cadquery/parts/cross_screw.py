from lib.features import *
# axis +x; Tr12x3 between the saddle brackets (thread per specification). README step 82: the -x stub is now a d8 shank from x -194 to -99.9 that the cross slide axis module drives through `cross_cpl` (coupling sleeve x -214..-174; module face at x -214).
part = (cyl(8, 94.2, (-194, 0, 0), (1, 0, 0))
        .union(cyl(12, 199.8, (-99.9, 0, 0), (1, 0, 0)))
        .union(cyl(8, 31, (99.9, 0, 0), (1, 0, 0)))
        .cut(box(118, -1.5, 2.5, 13, 3, 3)))
