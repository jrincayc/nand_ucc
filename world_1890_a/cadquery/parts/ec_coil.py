# Blow-out coil envelope (README step 83): 42 turns of d1.0 (d1.2 insulated; 7 per layer x 6 layers, step 99; was 30 turns of d1.2) around the yoke back bar, z 11.5..20.5; outer x 52.7..75.3, y 75.7..96.3 minus the bar (x 60..68, y 83..89). Series with the contacts: 9.3 A x 42 = 390 ampere-turns.
from lib.features import *
part = box(52.7, 75.7, 11.5, 22.6, 20.6, 9).cut(box(60, 83, 11, 8, 6, 10))
