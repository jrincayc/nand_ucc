import cadquery as cq
from dims import *
def case_cup():
    outer = cq.Workplane("XY").circle(CASE_OD / 2).extrude(CASE_H - FLOOR)
    cav = cq.Workplane("XY").workplane(offset=FLOOR).circle(CASE_OD / 2 - 0.5).circle(TUBE_OD / 2).extrude(CASE_H)
    hole = cq.Workplane("XY").circle(HOLE_D / 2).extrude(CASE_H)
    return outer.cut(cav).cut(hole)
def case_lid():
    return (cq.Workplane("XY").workplane(offset=CASE_H - FLOOR).circle(CASE_OD / 2).circle(HOLE_D / 2).extrude(FLOOR))
def tape_ring():
    z0 = FLOOR + 0.1
    return cq.Workplane("XY").workplane(offset=z0).circle(TAPE_RO).circle(TAPE_RI).extrude(TAPE_W)
def core():
    return cq.Workplane("XY").add(cq.Compound.makeCompound([case_cup().val(), case_lid().val(), tape_ring().val()]))
