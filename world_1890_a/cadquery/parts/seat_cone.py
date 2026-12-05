# Locating cone, 30 degree half angle, on a spigot. z=0 on the plate face.
import math
from lib.features import *

def make(d=20, tip=3, body=20, spigot=10, grip=12):
    h = (d-tip)/2/math.tan(math.radians(30))
    pts = [(0, -grip), (spigot/2, -grip), (spigot/2, 0), (d/2, 0), (d/2, body), (tip/2, body+h), (0, body+h)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0), (0, 1))
variants = {"station": (), "dock": (30, 4, 25, 16, 15)}
part = make()
