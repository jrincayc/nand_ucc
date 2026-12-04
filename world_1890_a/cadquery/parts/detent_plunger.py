from lib.features import *
# axis +x, tip at origin; tip fits the 6 mm spindle notch
tip_w, tip_l, body_d, body_l = 5.95, 8, 12, 30
part = (cyl(body_d, body_l, (tip_l, 0, 0), (1, 0, 0))
        .union(box(0, -tip_w/2, -4, tip_l, tip_w, 8))
        .cut(cyl(4.2, 10, (tip_l+body_l, 0, 0), (-1, 0, 0))))
