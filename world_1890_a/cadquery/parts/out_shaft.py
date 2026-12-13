# Output shaft of the lead screw drive (O): d15 from the coupling at the lead screw (z 0, lathe z -40) to the spigot that runs in the dog hub (z 158, lathe z 118).
# Keyseats 4 x 2: z 0..22 for the coupling, z 108..150 for the sliding dog collar. The drive sleeve (S) turns freely on this shaft.
from lib.features import *
part = (turned([(15, 150), (10, 8)])
        .cut(keyseat(15, 4, 2, 0, 22)).cut(keyseat(15, 4, 2, 108, 42)))
