# Step lever of the selector, 4 thick (z 24..28 on the plate). Origin: pivot (hole d6.2 on the post). The armature pad is the 3 mm tooth on the bar's lower edge over the
# core (x 7.5 to 10.5, gap 3.8 mm to the pole face, 0.4 left when the stroke ends); the d4.1 hole at x 29 takes the rivet of the drive pawl; the d4.1 hole at (-5.5, -3.5) hooks the return spring. Lever ratio 29 : 9 turns a 3.4 mm armature closing into a 10.5 mm stroke of the pawl at the rim.
from lib.features import *

OUT = [(-8, -6), (6, -6), (6, -2), (7.5, -2), (7.5, -4), (10.5, -4), (10.5, -2), (33, -2), (33, 4), (6, 4), (6, 6), (-8, 6)]
part = cq.Workplane().polyline(OUT).close().extrude(4).cut(cyl(6.2, 4)).cut(cyl(4.1, 4, (29, 0, 0))).cut(cyl(4.1, 4, (-5.5, -3.5, 0)))
