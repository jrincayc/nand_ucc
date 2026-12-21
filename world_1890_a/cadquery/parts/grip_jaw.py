# Jaw of the cradle gripper (right and left are mirrors). Inner face of the leg at x=0, nut block x 0..30 in the channel,
# lip toward -x under the cradle edge. Variants: bar (cradle up to d95 work), disc (d230 discs), fork_steady and fork_tail (spreader beams: leg drop 28 or 104 to clear the tailstock body,
# a 28 mm lip with a 22 wide slot that closes on the neck of a lift stud).
from lib.features import *

def make(drop=166, lip=20, slot=False, rim=False, pad=None):
    if pad:
        return make_rim(*pad)
    if rim:
        return make_rim()
    p = box(0, -28, -5, 30, 56, 29).union(box(0, -28, -drop, 20, 56, drop-5)).union(box(-lip, -28, -drop, lip, 56, 12))
    if slot:
        p = p.cut(box(-lip-1, -11, -drop-1, lip-10, 22, 14)).cut(cyl(22, 14, (-11, 0, -drop-1)))
    return p.cut(cyl(20.1, 30, (0, 0, 12.5), (1, 0, 0)))       # Tr20x4 nut bore, thread per specification
variants = {"bar": (166,), "disc": (329,), "fork_steady": (28, 28, True), "fork_tail": (104, 28, True), "rim": (0, 0, False, True), "barpad": (0, 0, False, False, (70, 14.85, 35, True))}
part = make()


# Rim jaw (pipe-grip): the leg ends in a pad with a 120 degree V notch on the horizontal diameter of a d230 disc. Faces at +-60 degrees to x,
# apex 21.8 behind the leg inner face (jaws closed on the disc at s = 10), pad 140 high (z +-70 about the axis) and protruding 18.6 toward the disc.
# Contact lines are 30 degrees above and below the diameter. pc: height of the disc axis under the body bottom. Leg 40 thick, 56 long (y).
def make_rim(pc=130, apex=21.8, half=70, serrate=False):
    t60 = math.tan(math.radians(60))
    xf = apex - half/t60                                          # pad face foot at |z| = half (negative: toward the disc)
    leg = box(0, -28, -pc+half-1, 40, 56, pc-half-4)
    pad = (cq.Workplane("XZ").polyline([(xf, half), (40, half), (40, -half), (xf, -half), (apex, 0)]).close()
           .extrude(28, both=True).translate((0, 0, -pc)))
    nut = box(0, -28, -5, 30, 56, 29)
    p = nut.union(leg).union(pad)
    if serrate:
        for pts in serrations(pc, apex, half):
            p = p.cut(cq.Workplane("XZ").polyline(pts).close().extrude(28, both=True))
    return p.cut(cyl(20.1, 30, (0, 0, 12.5), (1, 0, 0)))


# Bar pad (README step 119): the same pipe grip for the d95 bar itself, no cradle. Leg inner face at 40 when closed (edge 39, s 0), pad 70 high (z +-35 about the axis),
# 120 degree V with the apex 14.85 behind the leg face: the apex sits 54.85 = 47.5/sin60 from the bar axis, contact lines 30 degrees above and below the diameter.
# The bar axis is 70 under the body bottom (47.5 bar radius + 22.5 clearance). The foot of the pad protrudes 5.4 toward the bar from the leg face.
BAR_EDGE = 39                                   # gripper(edge=39): leg face at 40 + s


# Serrations of the bar pad (README step 120): V grooves 1.5 wide, 0.6 deep, 2.0 pitch, ridges along y (the bar axis), on both pad faces,
# 3 mm clear of each end of the face. Friction against the vertical load rises from about 0.15 to about 0.4.
def serrations(pc, apex, half, w=1.5, depth=0.6, pitch=2.0, margin=3.0):
    t60 = math.tan(math.radians(60)); xf = apex-half/t60
    out = []
    for sgn in (1, -1):
        A = (xf, sgn*half); B = (apex, 0.0)
        L = math.hypot(B[0]-A[0], B[1]-A[1]); u = ((B[0]-A[0])/L, (B[1]-A[1])/L)
        n = (-u[1], u[0]); n = n if n[0] > 0 else (-n[0], -n[1])         # into the material (toward +x)
        s0 = margin
        while s0+w <= L-margin:
            P0 = (A[0]+u[0]*s0, A[1]+u[1]*s0); P1 = (A[0]+u[0]*(s0+w), A[1]+u[1]*(s0+w))
            Q = ((P0[0]+P1[0])/2+n[0]*depth, (P0[1]+P1[1])/2+n[1]*depth)
            out.append([(a, b-pc) for a, b in (P0, Q, P1)])
            s0 += pitch
    return out
