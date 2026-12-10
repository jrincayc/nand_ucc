# Lift screw of the arm column, axis +z, z=0 at the bottom journal. Thread Tr20x4 per specification.
from lib.features import *

# shank 20..190 plain, thread 190..685 (Tr20x4)
part = turned([(16, 20), (20, 665), (16, 25), (34, 6), (10, 39)])
