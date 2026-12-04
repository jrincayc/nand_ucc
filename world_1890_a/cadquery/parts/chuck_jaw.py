from lib.features import *
# x = radial with the inner grip face at x=0, z = chuck axis (z=50 is the body face)
length, wid, step_x, pin_x = 44, 28, 22, 18
nose = (cq.Workplane("XY").polyline([(0, -3), (6, -3), (14, -wid/2), (length, -wid/2),
        (length, wid/2), (14, wid/2), (6, 3), (0, 3)]).close().extrude(38).translate((0, 0, 38)))
shape = (box(0, -10, 44, length, 20, 6.01)
         .union(box(0, -wid/2, 38, length, wid, 6.01))
         .union(box(0, -wid/2, 50, step_x, wid, 14.01))
         .union(box(step_x, -wid/2, 50, length-step_x, wid, 26)))
part = shape.intersect(nose).cut(cyl(10, 12, (pin_x, 0, 38)))
