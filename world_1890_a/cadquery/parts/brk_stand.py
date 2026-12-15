# Stand of the turntable brake release magnet (README step 75), steel block on the rear of the frame plate (z 30..40), carrying the detent bracket on its top (z 94).
# x 90..165, y -117..-80, z 40..94. Two M5 taps in the top at (117.5, -85) and (137.5, -85) for the bracket (head x 54, y +-10); two d18 wells from the top with d9 holes through
# to the frame plate at (100, -88) and (155, -88) (M8 bolts, nuts under the frame plate; the bracket goes on after the stand is bolted down).
from lib.features import *
part = box(90, -117, 40, 75, 37, 54)
for x in (117.5, 137.5):
    part = part.cut(cyl(4.2, 12, (x, -85, 94-12)))
for x in (100, 155):
    part = part.cut(cyl(9, 54, (x, -88, 40))).cut(cyl(18, 24, (x, -88, 94-24)))
