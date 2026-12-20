# Boom flange: bolts to the carriage face on 20 spacers; the boom tube is brazed into the counterbore.
# Boom frame: x along the boom from the carriage face, axis at y=0, z=0; the flange occupies x 20..40.
from lib.features import *

part = box(20, -100, -100, 20, 200, 200)
for y in (-50, 50):
    for z in (-40, 40):
        part = part.cut(cyl(13, 20, (20, y, z), (1, 0, 0)))    # M12 into the carriage
part = part.cut(cyl(170, 10, (30, 0, 0), (1, 0, 0)))           # tube counterbore
part = part.cut(cyl(16.1, 20, (20, 0, 0), (1, 0, 0)))          # screw journal
part = part.cut(cyl(4.2, 8, (22, 0, 45), (1, 0, 0)))            # M5 tap for the boom home stud (step 112), from the face at x 30
