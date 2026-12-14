from lib.features import *
# Chip bin on the bench (README step 58): 2 mm sheet steel tray 100 x 70 x 70 high (outer), open on top and with the +z wall cut away down to the floor (2 sill) so the brush can sweep chips in.
# Frame: lathe, bench y=-240 at the foot. Outer x -200..-100, z -745..-675. Inner width 96 takes the 90 wide brush head.
part = (box(-200, -240, -745, 100, 70, 70)
        .cut(box(-198, -238, -743, 96, 70, 66))
        .cut(box(-200, -238, -677, 100, 68, 2)))
