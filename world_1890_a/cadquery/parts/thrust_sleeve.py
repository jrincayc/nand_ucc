# Locates the lead screw endways; turned in the head bracket to shift it (thread pickup).
# z=0 is the tailward end. M30x1 modelled plain. Neck carries the keyed gear.
from lib.features import *

body_d, body_l, neck_d, neck_l = 30, 26, 24, 12.5
part = (turned([(body_d, body_l), (neck_d, neck_l)])
        .cut(cyl(15.03, body_l+neck_l))
        .cut(keyseat(neck_d, 4, 2, body_l, neck_l)))
