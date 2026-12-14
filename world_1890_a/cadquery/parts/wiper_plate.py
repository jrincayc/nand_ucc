# Backing plate of a way-bar wiper: steel 30 x 3 x 6.8 with two M4 tapped holes (x 7 and 23); held up in the saddle's pocket (30 x 9 x 7) by two M4 screws from the saddle top.
# Frame: y 0 = the plate's lower face (6 above the bar top), x along the bar width.
from lib.features import *
part = box(0, 0, 0.1, 30, 3, 6.8)
for x in (7, 23):
    part = part.cut(cyl(3.3, 3, (x, 0, 3.5), (0, 1, 0)))
