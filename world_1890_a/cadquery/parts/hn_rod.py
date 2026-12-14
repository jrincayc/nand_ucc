# Half-nut rod: d8, 712 long, runs in plain holes in the two screw brackets and the tail end plate; a flat 7.2 across (at 3.6 from the axis) along its whole length keys the pinion.
from lib.features import *
part = cyl(8, 712).cut(box(3.6, -5, 0, 2, 10, 712))
