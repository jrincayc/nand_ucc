# Tie spacers: plate to plate, and plate to bed end plate.
from lib.features import *

def make(length):
    return cyl(16, length).cut(cyl(8.5, length))
variants = {"tie": 186, "mount": 20, "drive": 118, "post_ab": 22, "post_s": 60}
part = make(186)
