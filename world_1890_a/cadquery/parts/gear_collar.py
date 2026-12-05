# Set-screw collar; a pair astride one bush locates a shaft endways.
from lib.features import *

def make(d=15):
    od = d+13
    return (cyl(od, 10).faces("<Z or >Z").edges().chamfer(0.5).cut(cyl(d+0.04, 10))
            .cut(cyl(4.2, od/2, (0, 0, 5), (1, 0, 0))))          # M5 set screw
variants = {"d15": (15,), "d25": (25,)}
part = make()
