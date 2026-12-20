# Stationary deck of the arm's turntable: bolts on the arm base hub top (axis on the stud). Bottom z=0.
from lib.features import *

r = 30*math.sqrt(0.5)
part = cyl(230, 20)
part = part.cut(cyl(210, 1.5, (0, 0, 18.5)).cut(cyl(170, 1.5, (0, 0, 18.5))))   # groove for the bronze ring
for x in (-50, 50):
    for y in (-60, 0, 60):
        part = part.cut(cyl(13, 20, (x, y, 0)))                # M12 bolts into the hub
for x in (-r, r):
    for y in (-r, r):
        part = part.cut(cyl(10.2, 15, (x, y, 5)))              # M12 for the pivot pin flange
part = part.cut(box(-10, -5, 0, 20, 125, 8)).cut(cyl(10, 20, (0, 0, 0)))   # wire groove under the deck and hole up to the pivot pin bore
part = part.cut(box(0, -20, 0, 68, 40, 8))                      # cross channel to the dock contact pins
for _y in (-6, 6):
    part = part.cut(cyl(5, 10, (-115, _y, 10), (1, 0, 0)))          # M6 taps in the deck edge at angle 180 for the home post (step 112)
