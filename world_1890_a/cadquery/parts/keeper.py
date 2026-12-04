from lib.features import *
# gap = space between bar face (x=70) and keeper: gib side or running fit
thick, lip, length = 14, 15, 180
def make(gap):
    x0 = 70+gap
    p = (box(x0, -192, -length/2, thick, 92, length)
         .union(box(70-lip, -192, -length/2, lip+gap+0.01, 11.98, length)))
    for z in (-70, 0, 70):
        p = p.cut(cyl(6.75, 20, (x0+7, -100, z), (0, -1, 0)))
        if gap > 1:
            p = p.cut(cyl(4.2, thick, (x0, -120, z), (1, 0, 0)))          # gib screws
    return p
variants = {"gib_side": 6, "plain": 0.02}
part = make(variants["gib_side"])
