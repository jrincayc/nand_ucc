# Flanged bronze bush for the gearbox plates.
from lib.features import *

part = cyl(22, 10).union(cyl(26, 2, (0, 0, -2))).cut(cyl(15.03, 12.01, (0, 0, -2)))
