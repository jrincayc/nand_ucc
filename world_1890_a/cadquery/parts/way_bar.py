from lib.features import *
# origin: lower inner corner at the tail end; x outward, y up, z toward headstock
wid, ht, length = 30, 80, 1040
def make(rear=False):
    part = box(0, 0, 0, wid, ht, length)
    for z in (95, 105, 460, 480, 675, 685):                   # brackets, spacer: M8 through
        part = (part.cut(cyl(8.5, wid, (0, 40 if z not in (460, 480) else 6, z), (1, 0, 0)))
                    .cut(cyl(14, 9, (wid-9, 40 if z not in (460, 480) else 6, z), (1, 0, 0))))
    for z in (820, 830):                                      # pedestal bracket of the drive sleeve: M8 through
        part = part.cut(cyl(8.5, wid, (0, 40, z), (1, 0, 0))).cut(cyl(14, 9, (wid-9, 40, z), (1, 0, 0)))
    part = part.cut(cyl(15.03, wid, (0, 12.8, 806), (1, 0, 0)))   # worm shaft (z 36), plain bearing
    if rear:
        part = part.cut(cyl(15.03, wid, (0, 12.8, 864), (1, 0, 0)))   # fork crank shaft (z 94)
        for z in (893, 900):                                  # M4 tapped, home contact bracket of the crank
            part = part.cut(cyl(3.3, 10, (0, 12.8, z), (1, 0, 0)))
    for z in (685, 701):                                     # M6 tapped from the outer face: bearing blocks of the pickup worm
        part = part.cut(cyl(5, 14, (wid, 20, z), (-1, 0, 0)))
    for z in (880, 970):                                     # headstock base M10
        part = part.cut(cyl(8.5, 22, (20, ht, z), (0, -1, 0)))
    for y in (20, 60):                                       # end plates M8
        part = part.cut(cyl(6.75, 22, (15, y, 0))).cut(cyl(6.75, 22, (15, y, length), (0, 0, -1)))
    return part
variants = {"rear": (True,)}
part = make(False)
