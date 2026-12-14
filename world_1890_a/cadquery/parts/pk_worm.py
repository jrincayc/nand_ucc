# Worm shaft of the thread pickup (README step 52), d15, 212 long. Local z 0 = x -100 in the lathe.
# Worm body d50.25 (root) at z 94..106: single start, module 1.5, pitch d54, lead 4.71, lead angle 1.7 degrees, od 57 (thread by specification, not modelled).
# Collars (gear_collar d15) locate it endways outside both bearing blocks; the 16 tooth gear sits at z 204..210 on a keyseat.
from lib.features import *
part = turned([(15, 94), (50.25, 12), (15, 106)]).cut(keyseat(15, 4, 2, 204, 6))
