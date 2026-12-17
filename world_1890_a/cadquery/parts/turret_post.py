from lib.features import *
# M16x2 coarse thread (real helix, step 90): y 6..22 (into the base), y 64..103 (clamp nut and its 4.5 mm of back-off) and y 110..123 (bridge lock nut); collar d26 y 103..109 carries the bridge, d4 dowel hole at z 10 (y 105..109).
# The nuts' and base's holes stay plain (d16, d14): the base's d14 hole overlaps the ridges, accepted as a threaded pair in lathe.threaded().
def rod(y0, l):                       # y0 even so that all zones share one phase
    return trap_thread(16, 2, 1.1, l).rotate((0, 0, 0), (1, 0, 0), -90).translate((0, y0, 0))
part = (rod(6, 16)
        .union(cyl(19.98, 42, (0, 22, 0), (0, 1, 0)))
        .union(rod(64, 39))
        .union(cyl(26, 6, (0, 103, 0), (0, 1, 0)))
        .union(cyl(16, 1, (0, 109, 0), (0, 1, 0)))                    # thread starts at y 110
        .union(rod(110, 13))
        .cut(cyl(4, 4, (0, 105, 10), (0, 1, 0))))
