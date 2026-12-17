# Stock compression spring of the turret lift: wire d1, outer d8.6 (mean d7.6), 8 turns in all (one closed turn at each end and 6 active turns), rate about 3.8 N/mm, FREE length 20.2 (README step 73): 16.2 with the turret lifted (4 mm compressed, 15 N each), 12.1 when clamped (31 N each). Drawn as a helical coil along +y from the origin (step 90; it was a d8.6 cylinder): the active pitch follows the length, (l - 3) / 6 (2.87 free, 2.2 lifted, 1.5 clamped); the end turns are closed (pitch 1).
from lib.features import *
R, D = 3.8, 1.0
def seg(pitch, h, z0):
    w = cq.Wire.makeHelix(pitch, h, R)
    return cq.Workplane("XZ").center(R, 0).circle(D/2).sweep(cq.Workplane().add(w), isFrenet=True).translate((0, 0, z0))
def make(l):
    p = (l-3)/6
    parts = [seg(1.0, 1.0, 0.5).val(), seg(p, 6*p, 1.5).val(), seg(1.0, 1.0, 1.5+6*p).val()]   # end to end, one compound
    c = cq.Compound.makeCompound(parts).rotate((0, 0, 0), (1, 0, 0), -90)         # z -> y
    return cq.Workplane().add(c)
variants = {"free": (20.2,), "lifted": (16.2,), "clamped": (12.1,)}
part = make(16.2)
