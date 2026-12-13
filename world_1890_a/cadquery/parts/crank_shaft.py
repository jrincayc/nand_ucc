# Shaft of the fork crank, d15, 41 long. z 0 is the module end (keyed sleeve coupling tt_coupling spans z -23..5); the crank disc sits on keyseat z 35..41 against the bar's inner face.
from lib.features import *
part = cyl(15, 41).cut(keyseat(15, 4, 2, 0, 5)).cut(keyseat(15, 4, 2, 35, 6))
