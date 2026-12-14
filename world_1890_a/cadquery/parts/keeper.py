from lib.features import *
# gap = space between bar face (x=70) and keeper: gib side or running fit
thick, lip = 14, 15
z0, z1 = -90, 62                      # front end trimmed from +90 to +62 (README step 52) so the pickup worm shaft passes under it at the head limit
def make(gap):
    x0 = 70+gap
    p = (box(x0, -192, z0, thick, 92, z1-z0)
         .union(box(70-lip, -192, z0, lip+gap+0.01, 11.98, z1-z0)))
    for z in (-70, 0):
        p = p.cut(cyl(6.75, 20, (x0+7, -100, z), (0, -1, 0)))
        if gap > 1:
            p = p.cut(cyl(4.2, thick, (x0, -120, z), (1, 0, 0)))          # gib screws
    return p
variants = {"gib_side": 6, "plain": 0.02}
part = make(variants["gib_side"])
