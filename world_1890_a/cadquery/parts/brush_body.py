# Body of the chip brush tool (README step 57). Frame as key_body: centre x=y=0, z=0 bottom of the main block, z=40 top. A lower block x -60..30, y +-35, z -100..0 takes the brush head
# by two M10 screws (blind taps 15 deep in its bottom face at x -40 and 10). No moving parts: the arm's own motion does the sweeping.
from lib.features import *

part = box(-150, -60, 0, 250, 120, 40).union(box(-60, -35, -100, 90, 70, 100))
for x, y in ((-80, -50), (80, -50), (0, 50)):
    part = part.cut(cyl(16, 15, (x, y, 25)))                    # spigots of the two cones and the flat (tool seats)
part = part.cut(cyl(14, 15, (0, 0, 25)))                        # M16 tapped hole for the pull stud
for y in (-51, -38, 38, 51):
    part = part.cut(cyl(12, 40, (-125, y, 0)))                  # sleeves of the four contact posts
for y in (-50, 50):
    part = part.cut(cyl(16, 12, (-60, y, 0)))                   # holes for the stand cones (tool stand)
for x in (-40, 10):
    part = part.cut(cyl(8.5, 15, (x, 0, -100)))                  # M10 tapped, brush head
