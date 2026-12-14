from lib.features import *
# Lead screw wiper bracket (README step 56), steel 3 mm: a vertical plate with the d26 seat of the felt ring round the screw (axis x 0, y -140) and a flange that bolts up
# into the saddle underside (y -100) by two M5. Frame as the lathe (pre-shift), z measured from the saddle centre, built for the +z end: plate z 35.5..38.5, flange z 38.5..46.
# variants: plus, minus (mirror about z 0 of the plate position: plate z -33.5..-30.5, flange -41..-33.5)
def make(side):
    p = (box(-24, -158, 35.5, 48, 58, 3)                       # plate y -158..-100
         .union(box(-24, -103, 38.5, 48, 3, 7.5))             # flange under the saddle
         .cut(cyl(26, 3, (0, -140, 35.5))))
    for x in (-15, 15):
        p = p.cut(cyl(5.5, 3, (x, -103, 42), (0, 1, 0)))
    return p if side == "plus" else p.mirror("XY").translate((0, 0, 5))
variants = {"plus": "plus", "minus": "minus"}
part = make("plus")
