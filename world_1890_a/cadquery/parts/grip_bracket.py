# Bracket of the gripper and spreader module (README step 104): a steel channel between the body's +x end face (x 180) and the module's output face (x 205).
# Frame as grip_body (z 0 bottom of the body, screw axis y 0, z 12.5). Plate B x 180..188 (y +-38, z 0..40) lies on the body end and takes two M8 (d9 at y +-28, z 12.5; taps in the body not drawn);
# plate A x 197..205 (y +-40, z -27.5..52.5) takes the module's four M5 on the 70 square (y +-35, z 12.5 +-35); two webs x 188..197 at y +-(30..38); d28 bore on the screw axis for the stub.
from lib.features import *

part = box(180, -38, 0, 8, 76, 40).union(box(197, -40, -27.5, 8, 80, 80))
part = part.union(box(188, 30, 0, 9, 8, 40)).union(box(188, -38, 0, 9, 8, 40))
part = part.cut(cyl(28, 25, (180, 0, 12.5), (1, 0, 0)))
for y in (-35, 35):
    for z in (-22.5, 47.5):
        part = part.cut(cyl(5.5, 8, (197, y, z), (1, 0, 0)))
for y in (-28, 28):
    part = part.cut(cyl(9, 8, (180, y, 12.5), (1, 0, 0)))
