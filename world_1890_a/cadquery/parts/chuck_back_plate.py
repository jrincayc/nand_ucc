from lib.features import *
# chuck frame: z=0 on spindle flange, +z forward, worm at +y
od, thick, hub_d, hub_l, bore = 160, 18, 35.95, 14, 28
worm_r, worm_z = 68, 25
part = (turned([(od, thick), (hub_d, hub_l)])
        .cut(cyl(bore, thick+hub_l))
        .cut(cyl(55.02, 8.2))                                           # register
        .cut(pcd_holes(3, 72, 9, thick, 0, 60))                         # M8 to spindle
        .cut(pcd_holes(3, 72, 14, 9, thick-9, 60))
        .cut(cyl(6, 10, (-18, 31.18, 0)))                               # dowel
        .cut(cyl(20.5, 30.4, (-15.2, worm_r, worm_z), (1, 0, 0))))
for a in (0, 180, 240, 300):
    part = (part.cut(cyl(6.5, thick, (72, 0, 0)).rotate((0, 0, 0), (0, 0, 1), a))
            .cut(cyl(11, 6, (72, 0, 0)).rotate((0, 0, 0), (0, 0, 1), a)))
