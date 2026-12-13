# Selector shaft: d8 from the plate's back face through banks and wheel (28), then a d6 stub (4) for the return spring. z=0 at the plate's back face.
from lib.features import *

part = turned([(8, 28), (6, 4)]).faces("<Z or >Z").edges().chamfer(0.5)
