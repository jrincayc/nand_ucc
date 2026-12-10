# Jaw of the cradle gripper (right and left are mirrors). Inner face of the leg at x=0, nut block x 0..30 in the channel,
# lip toward -x under the cradle edge. Variants: bar (cradle up to d95 work), disc (d230 discs).
from lib.features import *

def make(drop=166):
    p = box(0, -28, -5, 30, 56, 29).union(box(0, -28, -drop, 20, 56, drop-5)).union(box(-20, -28, -drop, 20, 56, 12))
    return p.cut(cyl(20.1, 30, (0, 0, 12.5), (1, 0, 0)))       # Tr20x4 nut bore, thread per specification
variants = {"bar": (166,), "disc": (329,)}
part = make()
