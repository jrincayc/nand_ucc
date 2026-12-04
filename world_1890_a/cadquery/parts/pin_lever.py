from lib.features import *
# fork straddles the pin neck; pivots on a cross pin; outer end pushed by an actuator
part = (box(25, 13.1, -4.8, 33, 4.6, 9.6)
        .cut(box(25, 13.1, -3.03, 8, 4.6, 6.06))
        .cut(cyl(3.02, 9.6, (38, 15.4, -4.8))))
