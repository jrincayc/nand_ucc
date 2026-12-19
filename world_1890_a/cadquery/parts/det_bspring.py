# Brush spring of the economiser: stock compression spring od 7, wire d0.9 (was 0.8, step 99), free length 24, 8 active turns, rate 3.6 N/mm, drawn compressed to 22.2 (y 17.8..40): about 6.4 N on the brush when it rides the plunger body, about 1.1 N at the relief.
from lib.features import *
part = cyl(7, 22.2, (70, 17.8, 16), (0, 1, 0)).cut(cyl(5.2, 22.2, (70, 17.8, 16), (0, 1, 0)))
