from lib.features import *
bore_d = 26
register_d, register_l = 55, 8
flange_d, flange_l = 90, 16
front_d, front_l = 45, 70
mid_d, mid_l = 42, 120
rear_d, rear_l = 40, 48
nut_d, nut_l = 39, 20
gear_d, gear_l = 35, 30
end_d, end_l = 33, 12
z_mid = register_l+flange_l+front_l
z_gear = z_mid+mid_l+rear_l+nut_l
total = z_gear+gear_l+end_l

part = (turned([(register_d, register_l), (flange_d, flange_l), (front_d, front_l),
                (mid_d, mid_l), (rear_d, rear_l), (nut_d, nut_l), (gear_d, gear_l), (end_d, end_l)])
        .faces("<Z").edges().chamfer(1)
        .faces(">Z").edges().chamfer(1)
        .cut(cyl(bore_d, total))
        .faces("<Z").edges(cq.selectors.RadiusNthSelector(0)).chamfer(1)   # centre seats
        .faces(">Z").edges(cq.selectors.RadiusNthSelector(0)).chamfer(1)
        .cut(keyseat(mid_d, 8, 3, z_mid+40, 50))        # drive pulley
        .cut(keyseat(gear_d, 5, 2, z_gear+3, 24))       # change gear
        .cut(pcd_holes(3, 72, 6.75, flange_l, register_l))  # M8 chuck screws
        .cut(box(flange_d/2-4, -3, register_l, 5, 6, flange_l))  # index notch
        .cut(cyl(6, 8, (18, 31.18, register_l))))              # chuck dowel
