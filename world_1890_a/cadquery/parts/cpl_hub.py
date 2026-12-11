# Wrist half of the tool changer: the dock latch at tool size. Underside z=0 (seating face); hub top z=40; slide pocket along y.
# Same pocket, stud bore and screw bore as the arm base, so latch_slide and latch_screw are reused.
from lib.features import *

r = 65*math.sqrt(0.5)
part = box(-70, -90, 0, 140, 230, 40)
for y in (-80, 80):
    part = part.cut(cyl(24, 20, (-50, y, 0)))                  # cone seats (blind, from below)
part = part.cut(cyl(44, 40, (0, 0, 0)))                        # stud bore
part = part.cut(box(-31.5, -70, 22, 63, 170, 18))              # slide pocket, floor z=22
part = part.cut(cyl(12.5, 40, (0, 100, 31), (0, 1, 0)))        # latch screw bore
for x in (-50, 50):
    for y in (-60, 0, 60):
        part = part.cut(cyl(10.2, 20, (x, y, 20)))             # M12 for the cover
for x in (-r, r):
    for y in (-r, r):
        part = part.cut(cyl(13, 40, (x, y, 0)))                # wrist bolts pass through
for x in (-51, -38, 38, 51):
    part = part.cut(cyl(12, 40, (x, 125, 0)))                  # sleeves of the four spring contacts
for x in (-22, 22):
    part = part.cut(cyl(16, 12, (x, 128, 12), (0, 1, 0)))      # spigots of the latch module posts, hub end face
