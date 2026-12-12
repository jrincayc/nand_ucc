# Frame of the turntable worm drive: bolts on the arm base's +x spoke; frame z=0 = arm base underside. Plate z 30..40, 10 thick:
# main plate x 118..300, y +-50 (four M10 holes into the spoke); two feet for the worm blocks (x 112..118, y -50..-30 and 30..50);
# a web (x 112..170, y 50..80) to the module wing (x 85..170, y 80..215). Everything stays outside radius 116 about the table axis
# (the deck, radius 115, is above z 40). A rear foot (x 112..170, y -95..-45) carries the brake post.
from lib.features import *

part = (box(118, -50, 30, 182, 100, 10)
        .union(box(112, -50, 30, 6, 20, 10)).union(box(112, 30, 30, 6, 20, 10))
        .union(box(112, 50, 30, 58, 30, 10))
        .union(box(85, 80, 30, 85, 135, 10))
        .union(box(112, -95, 30, 58, 50, 10)))
for x in (160, 255):
    for y in (-22, 22):
        part = part.cut(cyl(10.5, 10, (x, y, 30)))
