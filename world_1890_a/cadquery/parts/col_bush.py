# Bronze bush, pressed in; axis z. Variants: lift carriage, boom front (with a key rib inside), wrist roll, ram rear, nut driver spindle, key turner shaft.
from lib.features import *

def make(od=60, id=50, l=200, rib=0):
    b = cyl(od, l).cut(cyl(id, l))
    return b.union(box(id/2-rib, -6, 0, rib+0.5, 12, l)) if rib else b
variants = {"column": (), "boom": (150, 140, 60, 6), "wrist": (50, 40, 40), "ram": (150, 140, 60), "drive": (30, 24, 20), "key": (24, 16, 20), "tt_low": (22, 15, 17.5), "tt_top": (22, 15, 12), "car": (35, 25, 60)}
part = make()
