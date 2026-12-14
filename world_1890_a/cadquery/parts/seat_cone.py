# Locating cone, 30 degree half angle, on a spigot. z=0 on the plate face.
import math
from lib.features import *

def make(d=20, tip=3, body=20, spigot=10, grip=12, tap=10):
    h = (d-tip)/2/math.tan(math.radians(30))
    pts = [(0, -grip), (spigot/2, -grip), (spigot/2, 0), (d/2, 0), (d/2, body), (tip/2, body+h), (0, body+h)]
    p = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0), (0, 1))
    return p.cut(cyl(3.3, tap, (0, 0, -grip))) if tap else p        # M4 for the wire lug of the seated contact (station cones)
variants = {"station": (), "dock": (30, 4, 25, 16, 15, 0)}
part = make()
