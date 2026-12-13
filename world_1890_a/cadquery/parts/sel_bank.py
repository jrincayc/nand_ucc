# Contact bank (one level of the selector): fibre ring OD 56, ID 16, 2 thick; five d3.2 holes for brass contact screws at r 20 and 30, 60, 90, 120, 150 degrees,
# three d4.2 holes at r 25 for the stand-offs (90, 210, 330 degrees). Position 0 (home) has no contact.
from lib.features import *
import math

part = cyl(56, 2).cut(cyl(16, 2))
for g in (30, 60, 90, 120, 150):
    part = part.cut(cyl(3.2, 2, (20*math.cos(math.radians(g)), 20*math.sin(math.radians(g)), 0)))
for g in (90, 210, 330):
    part = part.cut(cyl(4.2, 2, (25*math.cos(math.radians(g)), 25*math.sin(math.radians(g)), 0)))
