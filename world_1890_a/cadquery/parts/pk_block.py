# Bearing block of the pickup worm shaft, bolted by two M6 to the outer face of a way bar. Frame: x 0 = the bar face, outward +x; shaft axis along x at y 0
# (the bar's bottom face is at y +8: the shaft passes 0.5 mm under the bars); z 0 = the worm's z.
from lib.features import *
part = (box(0, -30, -13, 20, 66, 26).cut(cyl(15.03, 20, (0, 0, 0), (1, 0, 0))))
for z in (-8, 8):
    part = part.cut(cyl(6.6, 20, (0, 28, z), (1, 0, 0)))
