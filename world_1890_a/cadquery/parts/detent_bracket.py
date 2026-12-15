from lib.features import *
# Bolts to the front face of the front bearing block (z=29) and carries the plunger guide (bore d12.05 along x at z 16) out past the chuck (radius 80), where the detent coil cup bolts on its end face (x=86).
x0, x1 = 49, 86
def make(w=30, tap=False):
    part = (box(x0, -w/2, 8.5, x1-x0, w, 20.5)
            .cut(cyl(12.05, x1-x0, (x0, 0, 16), (1, 0, 0))))
    for y in (-10, 10):
        part = part.cut(cyl(5.5, 20.5, (54, y, 8.5)))
    if tap:
        for y in (-38, 38):
            part = part.cut(cyl(4.2, 8, (x1, y, 16), (-1, 0, 0)))
        part = part.cut(cyl(8, 42, (70, 4, 16), (0, 1, 0)))                    # d8 radial bore for the economiser brush holder (README step 64), +y side face to the plunger bore
        for x in (62, 78):
            part = part.cut(cyl(3.3, 10, (x, 46, 16), (0, -1, 0)))             # M4 taps for the brush cap
    return part
variants = {"wide": (92, True)}
part = make()
