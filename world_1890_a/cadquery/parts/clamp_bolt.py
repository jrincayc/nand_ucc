# M10 clamp bolt, driven from above by the arm's nut driver; threads into the clamp bar.
# Axis z, head on top: head z 0..10, shaft down to z=-116 (base top to clamp bar underside).
from lib.features import *

def make(head_d=20, head_h=10, shank=10, length=116, drive=12):
    p = (cyl(head_d, head_h).faces(">Z").edges().chamfer(1)
         .union(cyl(shank, length, (0, 0, -length))))
    return p.cut(box(-drive/2, -drive/2, head_h-8, drive, drive, 8))
part = make()
