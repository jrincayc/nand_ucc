from lib.features import *
# thread M16 each end (per specification)
part = (cyl(14, 16, (0, 6, 0), (0, 1, 0))
        .union(cyl(19.98, 42, (0, 22, 0), (0, 1, 0)))
        .union(cyl(16, 18, (0, 64, 0), (0, 1, 0)))
        .cut(cyl(5, 8, (0, 82, 0), (0, -1, 0))))
