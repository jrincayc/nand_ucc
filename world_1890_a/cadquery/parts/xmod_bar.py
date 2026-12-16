# Cradle bar under the cross slide module (README step 84): steel flat x -330..-122, y -111..-103, z -40..40 (208 x 8 x 80); the module sits on it (bottom face y -103) and is held by four M5 screws up from the bar into its housing (d5.5 holes at x -300 and -240, z +-25); two M5 taps in the +x end face (y -107, z +-20, 15 deep) take the leg's screws.
from lib.features import *
part = box(-330, -111, -40, 208, 8, 80)
for x in (-300, -240):
    for z in (-25, 25):
        part = part.cut(cyl(5.5, 8, (x, -111, z), (0, 1, 0)))
for z in (-20, 20):
    part = part.cut(cyl(4.2, 15, (-122, -107, z), (-1, 0, 0)))
