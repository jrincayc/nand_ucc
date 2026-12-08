from lib.features import *
od, bore, length = 28, 15.02, 40
part = cyl(od, length).cut(cyl(bore, length))
part = (part.cut(cyl(4, od, (-od/2, 0, 10), (1, 0, 0)))          # pinned to the lead screw
        .cut(box(bore/2-1, -2, 21, 3, 4, length-21)))          # slides on the shaft's key
