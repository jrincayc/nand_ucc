from lib.features import *
d, length = 15, 566
part = (cyl(d, length).faces("<Z or >Z").edges().chamfer(0.5)
        .cut(keyseat(d, 4, 2, 494, 20)).cut(keyseat(d, 4, 2, 530, 20))   # stage B clutches
        .cut(cyl(4, d, (-d/2, 0, 10), (1, 0, 0))))
