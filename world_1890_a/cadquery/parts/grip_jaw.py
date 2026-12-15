# Jaw of the cradle gripper (right and left are mirrors). Inner face of the leg at x=0, nut block x 0..30 in the channel,
# lip toward -x under the cradle edge. Variants: bar (cradle up to d95 work), disc (d230 discs), fork_steady and fork_tail (spreader beams: leg drop 28 or 104 to clear the tailstock body,
# a 28 mm lip with a 22 wide slot that closes on the neck of a lift stud).
from lib.features import *

def make(drop=166, lip=20, slot=False, rim=False):
    if rim:
        return make_rim()
    p = box(0, -28, -5, 30, 56, 29).union(box(0, -28, -drop, 20, 56, drop-5)).union(box(-lip, -28, -drop, lip, 56, 12))
    if slot:
        p = p.cut(box(-lip-1, -11, -drop-1, lip-10, 22, 14)).cut(cyl(22, 14, (-11, 0, -drop-1)))
    return p.cut(cyl(20.1, 30, (0, 0, 12.5), (1, 0, 0)))       # Tr20x4 nut bore, thread per specification
variants = {"bar": (166,), "disc": (329,), "fork_steady": (28, 28, True), "fork_tail": (104, 28, True), "rim": (0, 0, False, True)}
part = make()


# Rim jaw (pipe-grip): the leg ends in a pad with a 120 degree V notch on the horizontal diameter of a d230 disc. Faces at +-60 degrees to x,
# apex 21.8 behind the leg inner face (jaws closed on the disc at s = 10), pad 140 high (z +-70 about the axis) and protruding 18.6 toward the disc.
# Contact lines are 30 degrees above and below the diameter. pc: height of the disc axis under the body bottom. Leg 40 thick, 56 long (y).
def make_rim(pc=130, apex=21.8, half=70):
    t60 = math.tan(math.radians(60))
    xf = apex - half/t60                                          # pad face foot at |z| = half (negative: toward the disc)
    leg = box(0, -28, -pc+half-1, 40, 56, pc-half-4)
    pad = (cq.Workplane("XZ").polyline([(xf, half), (40, half), (40, -half), (xf, -half), (apex, 0)]).close()
           .extrude(28, both=True).translate((0, 0, -pc)))
    nut = box(0, -28, -5, 30, 56, 29)
    p = nut.union(leg).union(pad)
    return p.cut(cyl(20.1, 30, (0, 0, 12.5), (1, 0, 0)))
