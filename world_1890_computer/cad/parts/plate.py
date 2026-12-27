import cadquery as cq
from dims import *
def centres():
    o = -(N - 1) * PITCH / 2
    return [(o + i * PITCH, o + j * PITCH) for j in range(N) for i in range(N)]
def plate():
    """16 x 16 core plate: pockets for the cases, clear holes, wire channels (row channels on the top face, column channels on the bottom),
    four mounting holes and corner stand-off bores for the stack rods."""
    p = cq.Workplane("XY").rect(PLATE, PLATE).extrude(PLATE_T)
    p = p.faces(">Z").workplane().pushPoints(centres()).hole(CASE_OD + 0.2, CASE_H + 0.1)   # pockets (depth 2.6 of 3.0)
    p = p.faces("<Z").workplane().pushPoints(centres()).hole(HOLE_D + 0.4)                    # clear hole through the floor
    o = -(N - 1) * PITCH / 2
    for k in range(N - 1):    # channels midway between rows (top face, along x) and columns (bottom face, along y)
        y = o + (k + 0.5) * PITCH
        p = p.cut(cq.Workplane("XY").workplane(offset=PLATE_T - 1.5).center(0, y).rect(PLATE - 2 * MARGIN + CASE_OD, 2.0).extrude(1.5))
        x = o + (k + 0.5) * PITCH
        p = p.cut(cq.Workplane("XY").center(x, 0).rect(2.0, PLATE - 2 * MARGIN + CASE_OD).extrude(1.5))
    d = PLATE / 2 - 6
    p = p.faces(">Z").workplane().pushPoints([(d, d), (-d, d), (d, -d), (-d, -d)]).hole(5.0)
    return p
