# Arm half of the dock: a three-spoke plate on the same seats, latched down on the stud.
# Underside z=0 (seating face); hub top z=40, spokes 30 thick; slide pocket along y.
from lib.features import *

seats = [(-150, -260), (-150, 260), (300, 0)]                   # as the dock plate
part = box(-70, -90, 0, 140, 230, 40)                          # hub
for s in seats:
    part = part.union(bar(*s, 60, 30, 0, 40))
for x, y in seats[:2]:
    part = part.cut(cyl(24, 20, (x, y, 0)))                    # cone seats (blind, from below)
part = part.cut(cyl(44, 40, (0, 0, 0)))                        # stud bore
part = part.cut(box(-31.5, -70, 22, 63, 170, 18))              # slide pocket, floor z=22
part = part.cut(cyl(12.5, 40, (0, 100, 31), (0, 1, 0)))        # latch screw bore
for x in (-50, 50):
    for y in (-60, 0, 60):
        part = part.cut(cyl(10.2, 20, (x, y, 20)))             # M12 for the turntable deck
for x in (44, 60):
    for y in (-14, 14):
        part = part.cut(cyl(12, 40, (x, y, 0)))                # sleeves of the four spring contacts
for x in (160, 255):
    for y in (-22, 22):
        part = part.cut(cyl(8.5, 15, (x, y, 15)))                # M10 for the turntable drive frame
for x in (-22, 22):
    part = part.cut(cyl(16, 12, (x, 128, 12), (0, 1, 0)))      # spigots of the latch module posts, hub end face
