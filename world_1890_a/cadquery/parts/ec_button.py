# Carbon contact button of the economiser contactor (step 99; was part of `ec_leaf` and `ec_post`): d5 along y at x 64, z 16. Leaf variant: 2 long, y 62.2..64.2, brazed on the leaf; post variant: 5.8 long, y 66.2..72, riveted under the strap (2.0 mm gap to the leaf button).
from lib.features import *
def make(l, y0):
    return cyl(5, l, (64, y0, 16), (0, 1, 0))
variants = {"leaf": (2.0, 62.2), "post": (5.8, 66.2)}
part = make(*variants["leaf"])
