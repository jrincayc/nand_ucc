# Brush bar (hard rubber or fibre): four blind bores d10 for carbon brushes and springs, tip face x=0 toward the rings, mount face x=l.
# Variants: wrist (24 long, bolted up from below), turn (54 long, bolted through the drum wall), shoe_col and shoe_boom (sliding shoes on the carriage and the ram). Width y +-14.
from lib.features import *

def make(l=24, depth=18, h=45, zs=(8, 17, 26, 35), mount="z", curved=False):
    p = box(0, -14, 0, l, 28, h)
    if curved:
        p = p.intersect(cyl(160, h, (-26, 0, 0)))               # mount face follows the drum wall (r 80 about the axis)
    for z in zs:
        p = p.cut(cyl(10, depth, (0, 0, z), (1, 0, 0)))
    for y in (-10, 10):
        if mount == "z":
            p = p.cut(cyl(6.8, 15, (l-12, y, 0)))
        else:
            p = p.cut(cyl(6.8, min(15, l-4), (l, y, 22), (-1, 0, 0)))
    return p
variants = {"wrist": (), "turn": (54, 40, 44, (7, 16, 25, 34), "x", True),
            "shoe_col": (24, 18, 45, (8, 17, 26, 35), "x"), "shoe_boom": (14, 10, 45, (8, 17, 26, 35), "x"),
            "shoe_cross": (14, 10, 36, (8, 17, 26), "x"),
            "shoe_cross4": (14, 10, 45, (8, 17, 26, 35), "x")}
part = make()
