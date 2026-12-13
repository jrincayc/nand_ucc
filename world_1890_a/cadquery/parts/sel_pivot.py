# Pivot post (d6 x 22, bought brass rod, pressed into the plate) or rivet (d4 x 8) of the selector's lever and pawl.
from lib.features import *

variants = {"post": (6, 22), "rivet": (4, 8), "pin": (4, 26), "pinhi": (4, 30)}
def make(d, l):
    return cyl(d, l)
part = make(6, 22)
