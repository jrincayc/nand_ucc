# Hanger carrying the two conductor shoes from the saddle's -x face. Frame: x -24..0 (face against the saddle at x=0), y as the lathe frame
# (-185..-99.5 after the centre-height shift), z 0..63 (shoe B centre 17, shoe A centre 49, saddle bolts at 21 and 41 from z 0 = zc+31).
# Two M5 into the saddle at y -108; four M8 to the shoes.
from lib.features import *
part = box(-24, -185, 0, 24, 85.5, 63)
for z in (21, 41):
    part = part.cut(cyl(5.5, 24, (-24, -108, z), (1, 0, 0)))
for y, zs in ((-120.5, (39, 59)), (-162.5, (7, 27))):
    for z in zs:
        part = part.cut(cyl(8.5, 24, (-24, y, z), (1, 0, 0)))
