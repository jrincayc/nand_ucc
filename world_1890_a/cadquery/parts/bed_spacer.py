from lib.features import *
part = box(-39.98, -180, 0, 79.96, 12, 30)
for z in (5, 25):
    part = part.cut(cyl(6.75, 80, (-40, -174, z), (1, 0, 0)))
