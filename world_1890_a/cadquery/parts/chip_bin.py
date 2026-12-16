from lib.features import *
# Chip bin on the bench (README steps 58 and 80): 2 mm sheet steel tray 150 x 120 high x 129 long (outer; was 160, shortened in step 89 because its floor crossed the conductor backplate `cb_back`, z -705), open on top and with the +z wall cut away down to the floor (2 sill) so the brush can sweep chips in.
# Enlarged in step 80 (was 100 x 70 x 70, about 430 cm3 inside; now about 2.6 litres) and emptied by hand at power lockout (Joshua, 2026-12-15): two d10 round bar handles are not drawn (stock rod bent, riveted to the -x and +x walls).
# Frame: lathe, bench y=-240 at the foot. Outer x -250..-100 (the +x wall stays at -100, so the brush's strip x -194..-104 is unchanged), z -835..-706. Inner width 146 takes the 90 wide brush head.
part = (box(-250, -240, -835, 150, 120, 129)
        .cut(box(-248, -238, -833, 146, 120, 125))
        .cut(box(-250, -238, -708, 150, 118, 2)))
