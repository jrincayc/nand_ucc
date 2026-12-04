from lib.features import *
# cross-slide frame: x travel, y along bed, z up
length, h, t, s = 220, 11.9, 5.96, 11.9/1.7320508
part = (cq.Workplane("YZ").polyline([(35.01, 0.05), (35.01+t, 0.05), (35.01+t+s, h), (35.01+s, h)])
        .close().extrude(length))
for k in range(4):
    part = part.cut(cyl(5, 3, (25+k*56.67, 46, 6), (0, -1, 0)))
