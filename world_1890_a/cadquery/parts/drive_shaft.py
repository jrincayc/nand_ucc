from lib.features import *
d, length = 15, 546
part = (cyl(d, length).faces("<Z or >Z").edges().chamfer(0.5)
        .cut(keyseat(d, 4, 2, 474, 20)).cut(keyseat(d, 4, 2, 510, 20))   # stage B clutches
        .cut(keyseat(d, 4, 2, 0, 22)))                                  # sliding key, coupling
