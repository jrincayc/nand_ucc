# Bronze steady pad, radial along +x; inner end at x=0.
from lib.features import *

part = box(0, -6, -22, 60, 11.98, 11.98).faces("<X").edges("|Z").chamfer(2)
