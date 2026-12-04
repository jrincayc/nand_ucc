from lib.features import *
od, crown, length, bore = 100, 1, 70, 42
part = (cq.Workplane("XZ").moveTo(bore/2, 0).lineTo(od/2-crown, 0)
        .threePointArc((od/2, length/2), (od/2-crown, length))
        .lineTo(bore/2, length).close().revolve(360, (0, 0), (0, 1))
        .cut(box(bore/2-1, -4, 0, 4.3, 8, length))                       # keyway
        .cut(cyl(5, od/2, (0, 0, 15), (0, 1, 0))))                       # set screw
