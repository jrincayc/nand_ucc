from lib.features import *
od, bore, length = 28, 15.02, 40
part = cyl(od, length).cut(cyl(bore, length))
for z in (10, 30):
    part = part.cut(cyl(4, od, (-od/2, 0, z), (1, 0, 0)))
