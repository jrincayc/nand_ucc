from lib.features import *
# the +x half; Tr20x4 per specification, bore drawn clear of the screw
part = (box(0.25, -153, -25, 17.75, 26, 50)
        .cut(cyl(20.5, 50, (0, -140, -25)))
        .cut(cyl(4, 12, (15, -140, 25), (0, 0, -1))))
