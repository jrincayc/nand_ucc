from lib.features import *
side, y0, y1 = 80, 22, 64
RIDGE = [(22, -4), (22, 4), (18.4, 0.4), (18.4, -0.4)]     # (y, z) section of a ridge, flat tip 0.8 wide; it seats on the flanks of the base grooves with the body 0.1 above the base top under the body, running along +x from x 26 to 40
part = (box(-side/2, y0, -side/2, side, y1-y0, side)
        .cut(cyl(20.02, y1-y0, (0, y0, 0), (0, 1, 0))))
face = (box(-side/2, 46, -side/2, 3, 10, side))                         # tongue groove
for z in (-22, 22):
    face = face.union(cyl(6.75, 15, (-side/2, 38, z), (1, 0, 0)))       # holder M8
for k in range(4):
    part = part.cut(face.rotate((0, 0, 0), (0, 1, 0), 90*k))
    r = cq.Workplane("YZ").polyline(RIDGE).close().extrude(40-26).translate((26, 0, 0))
    part = part.union(r.rotate((0, 0, 0), (0, 1, 0), 90*k))
for z in (-22, 22):                                                     # dowels of the index ring
    part = part.cut(cyl(4, 8, (0, y1-8, z), (0, 1, 0)))
