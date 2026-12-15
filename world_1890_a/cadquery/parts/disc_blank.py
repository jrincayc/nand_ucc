# Disc blank d230 x 60 with a chucking spigot d80 x 26 on the back face (Joshua, 2026-12-15). z=0 at the spigot end, the disc back face at z=26.
# The chuck jaws (grip height 26, bars to d95) hold the spigot; the disc then stands 26 beyond the chuck body face, clear of the body (r80).
from lib.features import *
part = cyl(80, 26.5).union(cyl(230, 60, (0, 0, 26)))
