from lib.features import *
# full: the whole d15 shaft (z -40..506 in the lathe frame). t: the thread train shaft from the dog hub (z 120..506), cross hole d4 at z 126 for the hub pin.
d = 15
def make(length, key, pin=None):
    p = (cyl(d, length).faces("<Z or >Z").edges().chamfer(0.5)
         .cut(keyseat(d, 4, 2, key, 56)))        # stage B cluster slides here (abs z 430..486)
    if pin is None:
        return p.cut(keyseat(d, 4, 2, 0, 22))    # sliding key, coupling
    return p.cut(cyl(4, 20, (-10, 0, pin), (1, 0, 0)))
variants = {"full": (546, 470), "t": (386, 310, 6)}
part = make(*variants["full"])
