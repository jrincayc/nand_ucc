from lib.features import *
# square drive with a lead-in; driven along its axis by a shared axis module
square, tip_l, shank_d, shank_l = 4.9, 12, 10, 60
tip = box(-square/2, -square/2, 0, square, square, tip_l).faces("<Z").edges().chamfer(1)
part = tip.union(cyl(shank_d, shank_l, (0, 0, tip_l))).cut(cyl(3, shank_d, (-5, 0, tip_l+shank_l-6), (1, 0, 0)))
