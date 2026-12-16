# Soft-iron U yoke of the blow-out coil (README step 83), head frame: legs x 60..68, y 62..89, z 5.5..11.5 and 20.5..26.5 (pole faces 9 mm apart at z 11.5 / 20.5, either side of the contacts at x 64); back bar y 83..89 carries the coil.
from lib.features import *
part = (box(60, 62, 5.5, 8, 27, 6).union(box(60, 62, 20.5, 8, 27, 6)).union(box(60, 83, 5.5, 8, 6, 21)))
