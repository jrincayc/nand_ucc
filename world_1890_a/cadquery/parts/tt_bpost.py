# Post of the brake band: block 25 x 24 x 10.4 on the frame plate; M5 tapped hole on top for the band lug, two d9 holes through the foot.
from lib.features import *

part = box(0, 0, 0, 25, 24, 10.4).cut(cyl(4.2, 8, (12.5, 12, 2.4)))
for x in (4, 21):
    part = part.cut(cyl(9, 10.4, (x, 12, 0)))
