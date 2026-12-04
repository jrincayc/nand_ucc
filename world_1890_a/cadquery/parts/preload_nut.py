from lib.features import *
od, minor, thick = 56, 37.4, 8
part = cyl(od, thick).cut(cyl(minor, thick))
for a in range(0, 360, 90):                                            # spanner slots
    part = part.cut(box(od/2-4, -3, 0, 5, 6, thick).rotate((0, 0, 0), (0, 0, 1), a))
part = part.cut(cyl(4.2, od/2, (0, 0, thick/2), (0.707, 0.707, 0)))    # lock screw
