# Gib against the rear bar, tailstock and steady rest.
from lib.features import *

def make(length):
    p = box(-39.98, -135, -length, 5.98, 15, length)
    for z in (-length+20, -20):
        p = p.cut(cyl(5, 2, (-34, -128, z), (-1, 0, 0)))
    return p
variants = {"tailstock": 90, "steady": 40}
part = make(90)
