from lib.features import *
# Chip pan under the bars (README step 56): 2 mm steel sheet sloping 8 mm across its 190 width (low edge at x -95), with a 9 high lip on the high edge (was 12; it touched the steady rest clamp, 2026-12-16) and a 12 high lip on both ends; a section is
# made for each stretch of the bed that is free of the pickup worm (variants front, rear). Lathe frame (final y); rests on shims on the bench (y -240), not drawn.
def make(z0, z1):
    l = z1-z0
    sheet = (cq.Workplane("XY").polyline([(-95, -229), (95, -221), (95, -219), (-95, -227)]).close().extrude(l).translate((0, 0, z0)))
    lip_hi = box(93, -221, z0, 2, 9, l)
    ends = [box(-95, -229, z0+d, 190, 12, 2) for d in (0, l-2)]
    p = sheet.union(lip_hi)
    for e in ends:
        p = p.union(e)
    return p
variants = {"front": (-768, -106), "rear": (-48, 268)}
part = make(*variants["front"])
