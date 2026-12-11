# Tr20x4 screw, axis +z, z=0 at one end; thread per specification (plain cylinders in the house style).
# Variants: column lift screw (845), boom screw (430).
from lib.features import *

def make(segs=((16, 20), (20, 755), (16, 25), (34, 6), (10, 39))):
    return turned(list(segs))            # lift: journal 16, shank + thread 190..775, journal, collar, stub
variants = {"lift": (), "boom": (((10, 20), (16, 20), (34, 6), (20, 384)),)}   # stub, journal, collar, thread 46..430
part = make()
