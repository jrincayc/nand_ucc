# Post of a tool stand: d30 rod (19.5 for the driver pad posts, to clear the module envelope), d16 spigot 12 long at the foot (into the plate), blind d10 x 12 at the top for the spigot of a cone or flat rest.
# Module posts: lift_mod 45 (axis module on the lift column top), hub_mod d24 x 28 (module on a latch hub end).
# Lengths (shaft, excluding the spigot) by tool: gripper bar 153, gripper disc 316, spreader tail 91, spreader steady 90 (so the wrist stays above its lowest point), driver cone 287, driver pad 257, key 77.
from lib.features import *

def make(l=153, d=30):
    return cyl(d, l).union(cyl(16, 12, (0, 0, -12))).cut(cyl(10, 12, (0, 0, l-12)))
variants = {"gripper_bar": (153,), "gripper_disc": (316,), "spreader_tail": (91,), "spreader_steady": (90,),
            "driver_cone": (287,), "driver_pad": (257, 19.5), "key": (77,), "brush": (140,), "lift_mod": (45,), "hub_mod": (28, 24)}
part = make()
