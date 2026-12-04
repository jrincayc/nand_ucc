from lib.features import *
# upper or lower half of a split flanged bush; flange at z=0
od, flange_od, flange_t = 56, 70, 5
def make(bore, length):
    p = turned([(flange_od, flange_t), (od, length-flange_t)]).cut(cyl(bore, length))
    p = p.cut(cyl(5, od, (0, 0, flange_t+(length-flange_t)/2), (0, 1, 0)))
    return p.intersect(box(-flange_od, 0.25, 0, 2*flange_od, flange_od, length))
variants = {"front": (45, 70), "rear": (40, 48)}
part = make(*variants["front"])
