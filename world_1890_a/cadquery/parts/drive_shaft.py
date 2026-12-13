from lib.features import *
d, length = 15, 546
part = (cyl(d, length).faces("<Z or >Z").edges().chamfer(0.5)
        .cut(keyseat(d, 4, 2, 470, 56))   # stage B cluster slides here (abs z 430..486)
        .cut(keyseat(d, 4, 2, 0, 22)))                                  # sliding key, coupling
