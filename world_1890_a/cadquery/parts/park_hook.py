# Hold-down hook at a parking place: bolted to the bench beside the rail, the arm lies 1 above the wheel tread (tread top 105 above the bench)
# and stops the wheel lifting when the arm leans out. Frame: post outer face x=0, base on the bench z=0; the arm runs towards -x over the wheel.
from lib.features import *

def make(contact=False):
    part = (box(0, -40, 0, 60, 80, 12).union(box(0, -30, 12, 30, 60, 111)).union(box(-48, -30, 106, 78, 60, 15)))
    for y in (-25, 25):
        part = part.cut(cyl(9, 12, (45, y, 0)))
    if contact:
        part = part.cut(box(-42, -15, 106, 8, 30, 1.5))      # pocket for the dock-seated contact (step 108), x over the wheel tread, 1.5 deep
    return part

variants = {"contact": (True,)}
part = make()
