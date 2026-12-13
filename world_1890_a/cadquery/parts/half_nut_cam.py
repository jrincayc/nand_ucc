from lib.features import *
from lib.gear import spur
import math
# turns about the screw axis; two spiral slots move the pins 3.5 mm; 46 teeth of module 1 on the rim take the rod pinion
od, bore, thick, r0, r1, sweep, slot_w = 48, 23.05, 5, 15, 18.5, 60, 4.05
def pt(a0, f):
    r, a = r0+(r1-r0)*f, math.radians(a0+sweep*f)
    return (r*math.cos(a), r*math.sin(a))
part = spur(1, 46, thick).cut(cyl(bore, thick))
for a0 in (0, 180):
    for i in range(7):
        part = part.cut(cq.Workplane().center(*pt(a0, i/6)).circle(slot_w/2).extrude(thick))
    for i in range(6):
        (ax, ay), (bx, by) = pt(a0, i/6), pt(a0, (i+1)/6)
        n = math.hypot(bx-ax, by-ay)
        ox, oy = -(by-ay)/n*slot_w/2, (bx-ax)/n*slot_w/2
        part = part.cut(cq.Workplane().polyline([(ax+ox, ay+oy), (bx+ox, by+oy),
                        (bx-ox, by-oy), (ax-ox, ay-oy)]).close().extrude(thick))
