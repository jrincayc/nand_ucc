# Fibre sleeve insulating a station cone from the plate (README step 53): tube od 16 x 10 in the plate hole, flange od 22 x 2 in the counterbore, bore 10.02 for the cone spigot.
# z 0 = the plate face; the flange top is flush with it, so the cone seats at the same height as before.
from lib.features import *
part = cyl(16, 10, (0, 0, -12)).union(cyl(22, 2, (0, 0, -2))).cut(cyl(10.02, 12, (0, 0, -12)))
