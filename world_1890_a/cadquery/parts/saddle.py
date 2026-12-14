from lib.features import *
import math
# z along the bed centred on the saddle, y relative to the spindle axis
half_x, half_z = 100, 90
rail_w, rail_h, rail_ang = 69.96, 12, 60
def rail():
    s = rail_h/math.tan(math.radians(rail_ang))
    return (cq.Workplane("YZ").polyline([(-76, -rail_w/2), (-64, -rail_w/2-s),
            (-64, rail_w/2+s), (-76, rail_w/2)]).close().extrude(2*half_x).translate((-half_x, 0, 0)))
part = (box(-half_x, -100, -half_z, 2*half_x, 24, 2*half_z).union(rail())
        .union(box(28, -115, -half_z, 11.98, 15.01, 2*half_z))              # guide rib
        .cut(box(-half_x, -72.2, -15, 2*half_x, 8.3, 30)))                  # nut channel
for x in (-18, 18):                                                        # apron M6
    for z in (-22, 22):
        part = part.cut(cyl(6.5, 36, (x, -100, z), (0, 1, 0))).cut(cyl(11, 7, (x, -71, z), (0, 1, 0)))
for x in (-77, 83):                                                        # keepers M8
    for z in (-70, 0, 70):
        part = part.cut(cyl(8.5, 24, (x, -100, z), (0, 1, 0))).cut(cyl(14, 9, (x, -85, z), (0, 1, 0)))
for x, d in ((-100, 1), (100, -1)):                                        # screw brackets M5
    for z in (-22, 22):
        part = part.cut(cyl(4.2, 14, (x, -88, z), (d, 0, 0)))
for z in (52, 72):                                                         # conductor-shoe hanger M5
    part = part.cut(cyl(4.2, 14, (-100, -88, z), (1, 0, 0)))
for x in (-12, 12):                                                        # cross-slide shoe hanger M5, in the +z end
    part = part.cut(cyl(4.2, 14, (x, -88, half_z), (0, 0, -1)))
for z in (-10, 20):                                                        # selector plate M5
    part = part.cut(cyl(4.2, 14, (-100, -105, z), (1, 0, 0)))
for x0 in (40, -70):                                                        # way-bar wipers (README step 56): pockets 30 x 9 x 7 in the underside at both ends, two M4 clearance holes each from the top
    for ze in (-90, 83):
        part = part.cut(box(x0, -100, ze, 30, 9, 7))
        for x in (x0+7, x0+23):
            part = part.cut(cyl(4.5, 15, (x, -76, ze+3.5), (0, -1, 0)))
for x in (-15, 15):                                                         # lead screw wiper brackets (README step 56): M5 blind taps up from the underside
    for z in (42, -37):
        part = part.cut(cyl(4.2, 10, (x, -100, z), (0, 1, 0)))

