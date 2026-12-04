# Common back of a turret tool holder, on the -x face; z positive is toward the chuck.
from lib.features import *
face = -40

def blank(depth, z0=-30, z1=40):
    p = (box(face-depth, 28, z0, depth, 48, z1-z0)
         .union(box(face, 46.02, z0, 2.98, 9.96, z1-z0)))
    for z in (-22, 22):
        p = (p.cut(cyl(8.5, depth+3, (face-depth, 38, z), (1, 0, 0)))
              .cut(cyl(14, 9, (face-depth, 38, z), (1, 0, 0))))
    return p
