from lib.features import *
# Felt wiper of the saddle rail, glued to the outer face of xw_plate (x -6..-3), 14 high, y 16..50, shaped to the dovetail section; the mirror piece takes the other flank (-y).
part = box(-6, 16, 0, 3, 34, 14).cut(dovetail_slot(69.96, 12, 60, 3).translate((-6, 0, 0)))
