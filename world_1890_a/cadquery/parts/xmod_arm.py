# Outrigger arm of the cross slide module's support, attempt 2 (README step 87), pre-shift y (final y is 20 lower): one steel piece milled from 239 x 56 x 10 bar, x -339..-100, z -89.5..-79.5 (clear of the cross slide's z +-70 and of its -z conductor strip, z -78..-70). Flange x -108..-100, y -96..-40 (final -116..-60) on the saddle's -x end face below the selector plate edge (final y -118) and the conductor hanger (z >= +31); arm x -339..-108, y -76..-40 (final -96..-60) passes over the conductor backplate (top final -96). Two M5 clearance holes d5.5 through the flange at y -91 and -81 (final -111, -101), z -82, tapped in the saddle (new), heads on the flange's -x face below the arm.
from lib.features import *
part = box(-339, -96, -89.5, 239, 56, 10).cut(box(-339, -96, -89.5, 231, 20, 10))
for y in (-91, -81):
    part = part.cut(cyl(5.5, 8, (-108, y, -84.5), (1, 0, 0)))
for y in (-66, -50):                  # M5 taps in the end (step 99): the back plate's two screws, along x, 12 deep, d4.2 tap drill
    part = part.cut(cyl(4.2, 12, (-339, y, -84.5), (1, 0, 0)))
