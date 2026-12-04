from lib.features import *
# neck takes the release lever; conical tip enters the bush
d, length = 10, 19
part = (cyl(d, length, (0, 0, 0), (0, 1, 0)).faces(">Y").edges().chamfer(2)
        .cut(cyl(d, 5, (0, 5, 0), (0, 1, 0)).cut(cyl(6, 5, (0, 5, 0), (0, 1, 0)))))
