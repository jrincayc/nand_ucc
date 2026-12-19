# Bracket of the rail car's drive module (README step 101): a steel L, 8 mm plate, milled from one block. Frame: module centre height z 0, module x 120..245 beside the car, end plate face x 245, side frame end face y 320 (right frame x 290..350, z -25..25).
# Plate A (x 245..253, y 322..402, z -40..40) bolts to the module's end plate by four M5 through bolts on the 70 square (y 362 +-35, z +-35); plate B (x 245..350, y 320..328, z -40..40) lies on the frame end face and takes two M8 into the frame (holes d9 at x 305 and 335, z +-0, drawn; taps in the frame not drawn).
from lib.features import *
part = box(245, 322, -40, 8, 80, 80).union(box(245, 320, -40, 105, 8, 80))
for y, z in ((362-35, -35), (362+35, -35), (362-35, 35), (362+35, 35)):
    part = part.cut(cyl(5.5, 8, (245, y, z), (1, 0, 0)))
for x in (305, 335):
    part = part.cut(cyl(9, 8, (x, 320, 0), (0, 1, 0)))
