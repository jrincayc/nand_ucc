# Flanged nut of the lift screw. z=0 at the body end; flange rests on the carriage top.
from lib.features import *

part = turned([(40, 48), (60, 12)]).cut(cyl(20.1, 60))         # Tr20x4 thread per specification
