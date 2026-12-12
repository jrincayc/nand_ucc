# Brake band, axis z: C-shaped steel strip (id 40.2, 1.5 thick, 20 wide) with a 6 slot, two ears (a stock bolt and spring pull them together:
# spring-set brake) and a lug at the other side bolted to the post. Local -y = up, +y = down once the shaft is laid along y.
from lib.features import *

part = cyl(43.2, 20).cut(cyl(40.2, 20)).cut(box(-3, -25, 0, 6, 25, 20))
part = part.union(box(3, -33.6, 0, 4, 13.2, 20)).union(box(-7, -33.6, 0, 4, 13.2, 20))
part = part.union(box(-6, 20.5, 0, 12, 9.1, 20))
part = part.cut(cyl(5.2, 14, (-10, -28, 10), (1, 0, 0))).cut(cyl(5.2, 9.1, (0, 20.5, 10), (0, 1, 0)))
