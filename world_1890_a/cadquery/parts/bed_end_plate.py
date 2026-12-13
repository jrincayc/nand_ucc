from lib.features import *
# y relative to the spindle axis; bars between y=-180 and -100
def make(thick):
    p = box(-70, -220, 0, 140, 120, thick).cut(cyl(15.03, thick, (0, -140, 0)))
    for x in (-55, 55):
        for y in (-160, -120):
            p = p.cut(cyl(8.5, thick, (x, y, 0)))
        p = p.cut(cyl(11, thick, (x, -205, 0)))          # bench
    return p.cut(cyl(8.2, thick, (28.095, -153.1, 0)))      # half-nut rod
variants = {"front": 12, "rear": 10}
part = make(variants["front"])
