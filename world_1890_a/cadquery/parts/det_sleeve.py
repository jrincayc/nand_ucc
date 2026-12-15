# Fibre sleeve of the economiser brush holder (README step 64), along y at x 70, z 16 in the d8 radial bore of the detent bracket: od 8, y 6.4..46; id 6.2 for y 6.4..11 (guides the brush tip), id 7.4 beyond (the brush collar stops on the step at y 11).
from lib.features import *
part = cyl(8, 39.6, (70, 6.4, 16), (0, 1, 0)).cut(cyl(6.2, 4.7, (70, 6.4, 16), (0, 1, 0))).cut(cyl(7.4, 35, (70, 11, 16), (0, 1, 0)))
