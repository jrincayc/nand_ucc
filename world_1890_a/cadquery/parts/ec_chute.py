# Arc chute of the economiser contactor (README step 83): two vulcanised-fibre plates 0.8 thick lining the pole faces, x 52..68, y 63..74, at z 11.5..12.3 (variant lo) and 19.7..20.5 (variant hi). Two parts since step 99 (the pair was two solids in one part).
from lib.features import *
def make(z0):
    return box(52, 63, z0, 16, 11, 0.8)
variants = {"lo": (11.5,), "hi": (19.7,)}
part = make(11.5)
