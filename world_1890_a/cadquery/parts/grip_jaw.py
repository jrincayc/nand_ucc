# Jaw of the cradle gripper (right and left are mirrors). Inner face of the leg at x=0, nut block x 0..30 in the channel,
# lip toward -x under the cradle edge. Variants: bar (cradle up to d95 work), disc (d230 discs), fork_steady and fork_tail (spreader beams: leg drop 28 or 104 to clear the tailstock body,
# a 28 mm lip with a 22 wide slot that closes on the neck of a lift stud).
from lib.features import *

def make(drop=166, lip=20, slot=False):
    p = box(0, -28, -5, 30, 56, 29).union(box(0, -28, -drop, 20, 56, drop-5)).union(box(-lip, -28, -drop, lip, 56, 12))
    if slot:
        p = p.cut(box(-lip-1, -11, -drop-1, lip-10, 22, 14)).cut(cyl(22, 14, (-11, 0, -drop-1)))
    return p.cut(cyl(20.1, 30, (0, 0, 12.5), (1, 0, 0)))       # Tr20x4 nut bore, thread per specification
variants = {"bar": (166,), "disc": (329,), "fork_steady": (28, 28, True), "fork_tail": (104, 28, True)}
part = make()
