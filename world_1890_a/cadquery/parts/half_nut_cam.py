from lib.features import *
import math
# turns about the screw axis; two spiral slots move the pins 3.5 mm
od, bore, thick, r0, r1, sweep, slot_w = 48, 23.05, 5, 15, 18.5, 60, 4.05
def pt(a0, f):
    r, a = r0+(r1-r0)*f, math.radians(a0+sweep*f)
    return (r*math.cos(a), r*math.sin(a))
part = cyl(od, thick).cut(cyl(bore, thick))
for a0 in (0, 180):
    for i in range(7):
        part = part.cut(cq.Workplane().center(*pt(a0, i/6)).circle(slot_w/2).extrude(thick))
    for i in range(6):
        (ax, ay), (bx, by) = pt(a0, i/6), pt(a0, (i+1)/6)
        n = math.hypot(bx-ax, by-ay)
        ox, oy = -(by-ay)/n*slot_w/2, (bx-ax)/n*slot_w/2
        part = part.cut(cq.Workplane().polyline([(ax+ox, ay+oy), (bx+ox, by+oy),
                        (bx-ox, by-oy), (ax-ox, ay-oy)]).close().extrude(thick))
part = part.cut(cyl(5, 8, (0, od/2, thick/2), (0, -1, 0)))                 # actuator pin
