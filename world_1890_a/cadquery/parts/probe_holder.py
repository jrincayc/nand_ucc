from lib.holder import *
depth, probe_d, z_probe = 16, 12.02, 20   # shared touch probe, pointing at the work
part = (blank(depth).cut(cyl(probe_d, depth, (face-depth, 60, z_probe), (1, 0, 0)))
        .cut(cyl(4.2, 12, (face-8, 76, z_probe), (0, -1, 0))))
