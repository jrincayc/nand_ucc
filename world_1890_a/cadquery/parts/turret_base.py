from lib.features import *
# y up from the cross-slide top; z along bed. Lift-and-turn Vee coupling (2026-12-13): four radial Vee grooves in the top face (r 26 to the edge) take four ridges under the turret body;
# four d9.2 holes take lift springs.
side, ht, spigot_d, spigot_l = 84, 22, 24.98, 7.8
GROOVE = [(22, -3.9), (22, 3.9), (18.1, 0)]                # (y, z) section of a groove, 0.1 narrower at the top than the ridge: the ridge flanks seat with the body 0.1 above the top face, running along +x from x 26 to the edge
SPRING = [(12.7, 12.7), (-12.7, 12.7), (12.7, -12.7), (-12.7, -12.7)]
part = (box(-side/2, 0, -side/2, side, ht, side)
        .union(cyl(spigot_d, spigot_l, (0, 0, 0), (0, -1, 0)))
        .cut(cyl(14, ht-6, (0, 6, 0), (0, 1, 0))))                      # post, M16
for x in (-35, 35):
    for z in (-35, 35):
        part = (part.cut(cyl(8.5, ht, (x, 0, z), (0, 1, 0)))
                    .cut(cyl(14, 9, (x, ht-9, z), (0, 1, 0))))
for q in SPRING:
    part = part.cut(cyl(9.2, 12, (q[0], 10, q[1]), (0, 1, 0)))
for k in range(4):
    g = cq.Workplane("YZ").polyline(GROOVE).close().extrude(42-26).translate((26, 0, 0))
    part = part.cut(g.rotate((0, 0, 0), (0, 1, 0), 90*k))
