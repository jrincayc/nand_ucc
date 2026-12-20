# Home pin of the turntable (README step 107): brass pin d6 x 14.3, six pressed into the blind hole in the top of the rim at r 105 (angle 180), eight standing above the rim top.
# It runs under the contact leaf of `home_post` once per turn. Frame: axis z, z 0..14.3.
from lib.features import *

def make(l=14.3):
    return cyl(6, l)

variants = {"roll": (5.5,)}     # roll home pin: d6 x 5.5, five pressed into a blind hole in the wrist head, 0.5 above its top (step 109)
part = make()
