# Fork of the dog collar, driven by a crank. Local frame: groove centre at the origin, ring z +-2.8 (groove 6 wide), opening toward +x; the crank pin works in the slot of the block at x -32..-20.
# Crank shaft axis at y -27.2 (below the output shaft): the pin (d5) swings 10 mm up from there and 10 mm to either side, so the slot runs y -30..-14.4 and is 5.4 wide.
from lib.features import *
part = (cyl(50, 5.6, (0, 0, -2.8)).union(box(-32, -38, -13, 12, 32, 26))
        .cut(cyl(34.4, 9, (0, 0, -4.5))).cut(box(0, -17.2, -4.5, 25, 34.4, 9))
        .cut(box(-33, -30, -2.7, 14, 15.6, 5.4)))
