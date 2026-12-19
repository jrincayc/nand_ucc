# Head-end junction rails (README step 86): vulcanised-fibre rail 12 thick on the bench (y -240..-228), z 283..293, between the head end plate (z 270..280) and gearbox plate_a (z 300). Variant a: x -120..180 with 30 M4 brass studs d4 x 8 (y -228..-220) at x -115 + 10 k; variant b: x 245..345 with 10 studs at x 250 + 10 k (clear of the spindle drive tie rod at x 222..238). Studs on the rail centre line z 288. 40 studs for the wires of wires.txt (s00..s29 on a, s30..s39 on b).
from lib.features import *
def make(x0=-120, n=30, xs=-115, length=300, studs=True):
    p = box(x0, -240, 283, length, 12, 10)
    for k in range(n if studs else 0):
        p = p.union(cyl(4, 8, (xs+10*k, -228, 288), (0, 1, 0)))
    return p
variants = {"a": (-120, 30, -115, 300, False), "b": (245, 10, 250, 100, False)}   # checkable form without studs; lathe.py and wire_route.py call make(*v[:4]) for the whole rail
part = make(*variants["a"])         # the checkable part is the fibre bar; the brass studs are bought rod, tapped in (spec)
