from lib.features import *
thick = 19.8
def make(head, thick=19.8, bore=None, holes=(4.9, 14.9)):
    """head: tapped M30x1 for the thrust sleeve, with a screw and bronze pad to take up its play."""
    part = box(-39.98, -162, 0, 79.96, 44, thick).cut(cyl(bore or (30 if head else 15.02), thick, (0, -140, 0)))
    for x in (-40, 24):                                      # M8 from outside the bars
        for z in holes:
            part = part.cut(cyl(6.75, 16, (x, -140, z), (1, 0, 0)))
    part = part.cut(cyl(8.2, thick, (28.095, -153.1, 0)))            # half-nut rod, plain bearing
    part = part.cut(cyl(4, 22, (0, -118, thick/2), (0, -1, 0)))      # oil
    if head:
        part = part.cut(cyl(6.75, 9, (0, -162, thick/2), (0, 1, 0)))   # M8, from below
    return part
variants = {"head": (True,), "tail": (False,), "ped": (False, 22, 30.05, (6, 16))}
part = make(*variants["head"])
