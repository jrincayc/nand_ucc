# Idler pin of the boom drive gear chain: d10 pin 20 long (the gear runs on it), d8 spigot 6 long pressed into the carriage face.
# Axis +z, spigot z -6..0, pin z 0..20.
from lib.features import *

part = cyl(10, 20).union(cyl(8, 6, (0, 0, -6)))
