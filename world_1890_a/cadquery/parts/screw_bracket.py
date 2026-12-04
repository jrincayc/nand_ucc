from lib.features import *
thick = 19.8
part = box(-39.98, -162, 0, 79.96, 44, thick).cut(cyl(15.02, thick, (0, -140, 0)))
for x in (-40, 24):                                      # M8 from outside the bars
    for z in (4.9, 14.9):
        part = part.cut(cyl(6.75, 16, (x, -140, z), (1, 0, 0)))
part = part.cut(cyl(4, 22, (0, -118, thick/2), (0, -1, 0)))      # oil
