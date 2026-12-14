from lib.features import *
# Felt ring round the lead screw, 3 thick, od 26 (glued into the seat of ls_bracket), bore 20.0 (the thread crest); slit on one side (x +-0.5, y>0) so it can be sprung over the screw.
part = cyl(26, 3).cut(cyl(20, 3)).cut(box(-0.5, 0, 0, 1, 14, 3))
