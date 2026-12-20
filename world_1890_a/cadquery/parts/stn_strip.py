# Terminal strip of a station (README step 110): fibre bar 12 x 6 on the bench beside the plate's -x edge, with two d4.5 holes for M4 brass terminal studs (two nuts each, not drawn)
# at the cone rows (y +-za) and two M5 clearance holes at the ends (screws into the bench). Station frame: x across, y along, z up from the plate face; bar x -126..-114, z -12..-6.
from lib.features import *

def make(l=340, za=150):
    p = box(-126, -l/2, -12, 12, l, 6)
    for y in (-l/2+15, l/2-15):
        p = p.cut(cyl(5.5, 6, (-120, y, -12)))
    for y in (-za, za):
        p = p.cut(cyl(4.5, 6, (-120, y, -12)))
    return p

variants = {"short": (140, 50)}
part = make()
