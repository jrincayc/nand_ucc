from lib.features import *
# Coupling sleeve between the cross slide axis module and the cross screw (README step 82): steel od 24 x 40, x -214..-174 (module face at -214, shaft d15 projecting 20 into it).
# d15 bore over -214..-194 (module shaft, key 5 x 5 not drawn, set screw M5 radial at x -204), d8 bore over -194..-174 (screw shank, taper pin d3 across at x -184, not drawn).
part = (cyl(24, 40, (-214, 0, 0), (1, 0, 0))
        .cut(cyl(15, 20, (-214, 0, 0), (1, 0, 0)))
        .cut(cyl(8, 20, (-194, 0, 0), (1, 0, 0))))
