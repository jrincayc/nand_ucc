from lib.features import *
od, bore, length = 14, 10.02, 10
part = (cyl(od, length, (0, 0, 0), (0, 1, 0)).cut(cyl(bore, length, (0, 0, 0), (0, 1, 0)))
        .faces("<Y").edges().chamfer(0.5))
