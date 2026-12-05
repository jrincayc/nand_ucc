from lib.features import *
# tongue drive with lead-in chamfers; driven along its axis by a shared axis module
d, length, tongue, tip_l = 10, 72, 4.9, 4.8
part = cyl(d, length)
for s in (1, -1):
    part = (part.cut(box(tongue/2 if s > 0 else -d, -d, 0, d-tongue/2, 2*d, tip_l))
                .cut(cq.Workplane("XZ").polyline([(s*(tongue/2-1), 0), (s*d, 0), (s*d, d-tongue/2+1)])
                     .close().extrude(d, both=True).intersect(box(-d, -d, 0, 2*d, 2*d, tip_l))))
part = part.cut(cyl(3, d, (-d/2, 0, length-6), (1, 0, 0)))
