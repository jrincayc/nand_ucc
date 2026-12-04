from lib.features import *
import math
# three identical circular-arc slots move the jaw pins; worm teeth on a sector
od, bore, thick = 124, 36, 14
e, R, slot_w, slot_d = 18, 40, 10.05, 8
phi0, phi1 = 72, 160
module, sector0, teeth, step = 2, 45, 19, 6
def pt(phi):
    return (e+R*math.cos(math.radians(phi)), R*math.sin(math.radians(phi)))
def arc_slot():
    path = (cq.Workplane("XY").moveTo(*pt(phi0))
            .threePointArc(pt((phi0+phi1)/2), pt(phi1)))
    c = lambda r: cq.Workplane("XY").center(e, 0).circle(r).extrude(slot_d)
    a0, a1 = math.radians(phi0), math.radians(phi1)
    far = 3*R
    wedge = (cq.Workplane("XY").polyline([(e, 0), (e+far*math.cos(a0), far*math.sin(a0)),
             (e+far*math.cos((a0+a1)/2), far*math.sin((a0+a1)/2)),
             (e+far*math.cos(a1), far*math.sin(a1))]).close().extrude(slot_d))
    s = c(R+slot_w/2).cut(c(R-slot_w/2)).intersect(wedge)
    for phi in (phi0, phi1):
        s = s.union(cq.Workplane("XY").center(*pt(phi)).circle(slot_w/2).extrude(slot_d))
    return s.translate((0, 0, thick-slot_d))
part = cyl(od, thick).cut(cyl(bore, thick))
slot = arc_slot()
for k in range(3):
    part = part.cut(slot.rotate((0, 0, 0), (0, 0, 1), 120*k))
gap = (cq.Workplane("XY").polyline([(od/2-4.4, -1.1), (od/2+1, -2.6), (od/2+1, 2.6), (od/2-4.4, 1.1)])
       .close().extrude(thick))
for i in range(teeth):
    part = part.cut(gap.rotate((0, 0, 0), (0, 0, 1), sector0+i*step))
