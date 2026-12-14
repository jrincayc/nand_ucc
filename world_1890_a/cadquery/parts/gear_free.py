# The idler of the thread gearbox (module 1.5, 30 teeth), running on its shaft. The driven gears of the stages are sliding clusters (parts/cluster.py);
# TEETH lists the driven gears' tooth counts for the gearbox and spindle drive scripts.
from lib.features import *

from lib.gear import spur
m, width = 1.5, 12
TEETH = {"idler": 30, "a63": 63, "a72": 72, "a49": 49, "b48": 48, "b64": 64, "d48": 48, "d72": 72}
def make(z, bore=15.04, m=m, width=width):
    return spur(m, z, width, ch=m).cut(cyl(bore, width))
variants = {"idler": (30,)}
part = make(*variants["idler"])
