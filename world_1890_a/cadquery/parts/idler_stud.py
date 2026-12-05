# Fixed stud for the idler gear, nutted behind plate A.
from lib.features import *

part = (cyl(12, 13.01, (0, 0, -13)).union(cyl(20, 4))
        .union(cyl(15, 12.1, (0, 0, 3.99)))
        .cut(cyl(5, 12, (0, 0, 4.09))))        # M6: washer retains the gear
