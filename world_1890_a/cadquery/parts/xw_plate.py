from lib.features import *
# Cross-slide wiper plate (README step 56), steel 3 mm, screwed to the slide's end face x=0 by two M5 (y +-55, z 24); mirrored and moved 220 for the far end.
# Frame = cross-slide frame (x travel, y along the bed, z up); plate occupies x -3..0.
# Relief round the saddle rail (dovetail + 1) and a window over the cross-screw bracket (y +-16, z 0..22.5) leave the plate as a bridge z 22.5..32 and two legs.
part = (box(-3, -62, 0, 3, 124, 32)
        .cut(box(-3, -16, 0, 3, 32, 22.5))
        .cut(dovetail_slot(69.96+2, 13, 60, 3).translate((-3, 0, 0)))
        .cut(dovetail_slot(69.96+2, 13, 60, 3).translate((-3, 0, 0))))
for y in (-55, 55):
    part = part.cut(cyl(5.5, 3, (-3, y, 24), (1, 0, 0)))
