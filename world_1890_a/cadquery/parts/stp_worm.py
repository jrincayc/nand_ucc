# Worm shaft of the stepper path to the lead screw, d15, 155 long. Local z 0 is the module end (the d15 module shaft ends at z 0; keyed sleeve coupling tt_coupling spans z -23..5).
# Worm collar d18 at z 60..90 (3 start, module 1.5, lead 14.14, od 24.75; thread by specification, not drawn). A d15 set collar at z 145..155 against the far bar.
from lib.features import *
part = turned([(15, 60), (18, 30), (15, 65)]).cut(keyseat(15, 4, 2, 0, 5))
