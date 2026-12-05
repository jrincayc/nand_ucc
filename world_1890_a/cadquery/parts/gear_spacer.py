# Sleeve between gears, clutches and bushes on a shaft; one script, any length and bore.
from lib.features import *

def make(length, d=15):
    return cyl(d+7, length).cut(cyl(d+0.1, length))
variants = {"gearbox": (24,), "drive": (10, 25)}
part = make(*variants["gearbox"])
