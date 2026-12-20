# Cradle gripper body. z=0 bottom, centre x=0 y=0. Channel open at the bottom holds the screw and the jaw nuts.
from lib.features import *

part = box(-180, -60, 0, 360, 120, 40).cut(box(-170, -30, -1, 340, 60, 26))
part = part.cut(cyl(16.1, 11, (-181, 0, 12.5), (1, 0, 0))).cut(cyl(16.1, 11, (170, 0, 12.5), (1, 0, 0)))
for x, y in ((-80, -50), (80, -50), (0, 50)):
    part = part.cut(cyl(16, 15, (x, y, 25)))                   # spigots of the two cones and the flat (tool seats)
part = part.cut(cyl(14, 15, (0, 0, 25)))                       # M16 tapped hole for the pull stud
for y in (-51, -38, 38, 51):
    part = part.cut(cyl(12, 40, (-125, y, 0)))                 # sleeves of the four contact posts
for y in (-50, 50):
    part = part.cut(cyl(16, 12, (-60, y, 0)))                   # holes for the stand cones (tool stand)
for _y in (-28, 28):
    part = part.cut(cyl(6.8, 8, (172, _y, 12.5), (1, 0, 0)))        # M8 taps for the module bracket (step 112), 8 deep in the 10 thick end wall
