from lib.features import *
od, crown, length, bore = 100, 1, 70, 42
def make(od=od, length=length, bore=bore, key=8):
    return (cq.Workplane("XZ").moveTo(bore/2, 0).lineTo(od/2-crown, 0)
            .threePointArc((od/2, length/2), (od/2-crown, length))
            .lineTo(bore/2, length).close().revolve(360, (0, 0), (0, 1))
            .cut(box(bore/2-1, -key/2, 0, 1.3+key*0.375, key, length))                       # keyway
            .cut(cyl(5, od/2, (0, 0, min(15, length/2)), (0, 1, 0))))                       # set screw
# spindle; jackshaft; countershaft (motor belt); motor
variants = {"spindle": (), "jack": (100, 70, 25, 6), "counter": (225, 40, 25, 6), "motor": (45, 40, 19, 6)}
part = make()
