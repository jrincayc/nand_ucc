# Guide rod of a shift fork: drill rod d10, ends in blind holes of the two plates.
from lib.features import *

def make(length):
    return cyl(10, length).faces("<Z or >Z").edges().chamfer(0.5)
variants = {"ab": (202,), "s": (134,)}
part = make(202)
