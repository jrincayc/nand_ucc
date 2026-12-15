# Carbon brush of the economiser (README step 64): tip d6 x 5.2 and collar d7.2 x 6.8 on the step of the sleeve (y 11); the tip end is y 5.8 when stopped and rubs the plunger body (r 6 at y 6) at x 70, z 16, or hangs 1.3 clear above the d9 relief (r 4.5) when the plunger is home.
from lib.features import *
part = cyl(6, 5.2, (70, 5.8, 16), (0, 1, 0)).union(cyl(7.2, 6.8, (70, 11, 16), (0, 1, 0)))
