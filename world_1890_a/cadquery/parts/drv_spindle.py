# Spindle of the nut driver: 12 square drive with a lead-in chamfer at z=0, d24 shaft, M16 neck for the stop nut.
# Frame: tip z=0, up to z=356 (tip 300 below the body, 56 above it). Keyseat 6 x 3 over z 288..318 lets the wheel slide 10 along it
# (float of the spring).
from lib.features import *

part = (box(-6, -6, 0, 12, 12, 14).faces("<Z").edges().chamfer(1.5)
        .union(cyl(24, 326, (0, 0, 14))).union(cyl(16, 16, (0, 0, 340))))
part = part.cut(keyseat(24, 6, 3, 288, 30))
