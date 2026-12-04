from lib.features import *
d, length = 10, 25.5
part = cyl(d, length).faces("<Z or >Z").edges().chamfer(0.5)
