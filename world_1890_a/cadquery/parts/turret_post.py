from lib.features import *
# thread M16 y 6..22 (into the base), M16 y 64..103 (clamp nut and its 4.5 mm of back-off) and y 109..123 (bridge lock nut); collar d26 y 103..109 carries the bridge, d4 dowel hole at z 10 (y 105..109)
part = (cyl(14, 16, (0, 6, 0), (0, 1, 0))
        .union(cyl(19.98, 42, (0, 22, 0), (0, 1, 0)))
        .union(cyl(16, 39, (0, 64, 0), (0, 1, 0)))
        .union(cyl(26, 6, (0, 103, 0), (0, 1, 0)))
        .union(cyl(16, 14, (0, 109, 0), (0, 1, 0)))
        .cut(cyl(4, 4, (0, 105, 10), (0, 1, 0))))
