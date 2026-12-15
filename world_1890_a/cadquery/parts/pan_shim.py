from lib.features import *
# Support block of the chip pan (README step 78): mild steel 20 x h x 30 on the bench, under the pan sheet. The sheet underside slopes from y -229 (low edge x -95) to y -221 (high edge x 95), bench y -240:
# variants low (h 11.2, block x -90..-70, tops at the sheet underside at the block's low edge, -228.8) and high (h 17.9, x 70..90, underside -222.05 at its low edge); the sheet touches along that edge, up to 0.4 mm clear over the rest, and is tacked to the blocks. Foot at y 0, z 0..30.
def make(h):
    return box(-10, 0, 0, 20, h, 30)
variants = {"low": (11.2,), "high": (17.9,)}
part = make(*variants["low"])
