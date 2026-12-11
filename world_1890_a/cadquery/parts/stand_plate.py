# Base plate of a tool stand, screwed to the bench. Top face z=0, 12 thick. Four post spigot holes d16 (press fit) and four bench screw holes d9.
# Variants (post x positions in the tool frame, plate x extent): grip (cones x -60, pads x 100), drv (pads x 150), key (pads x 80).
from lib.features import *

t = 12
def make(xp=100, x0=-90, x1=130):
    p = box(x0, -80, -t, x1-x0, 160, t)
    for x in (-60, xp):
        for y in (-50, 50):
            p = p.cut(cyl(16, t, (x, y, -t)))
    for x in (x0+12, x1-12):
        for y in (-68, 68):
            p = p.cut(cyl(9, t, (x, y, -t)))
    return p
variants = {"grip": (100, -90, 130), "drv": (150, -90, 180), "key": (80, -90, 110)}
part = make()
