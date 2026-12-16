# Arc chute of the economiser contactor (README step 83): two vulcanised-fibre plates 0.8 thick lining the pole faces, x 52..68, y 63..74, at z 11.5..12.3 and 19.7..20.5.
from lib.features import *
part = box(52, 63, 11.5, 16, 11, 0.8).union(box(52, 63, 19.7, 16, 11, 0.8))
