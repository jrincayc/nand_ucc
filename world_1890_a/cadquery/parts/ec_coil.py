# Blow-out coil envelope (README step 83): about 30 turns of d1.2 (d1.45 insulated; 6 per layer x 5 layers) around the yoke back bar, z 11.5..20.5; outer x 52.7..75.3, y 75.7..96.3 minus the bar (x 60..68, y 83..89). Series with the contacts: 9.3 A x 30 = 280 ampere-turns.
from lib.features import *
part = box(52.7, 75.7, 11.5, 22.6, 20.6, 9).cut(box(60, 83, 11, 8, 6, 10))
