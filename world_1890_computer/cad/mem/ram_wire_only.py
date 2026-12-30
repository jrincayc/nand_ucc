"""Wire-only RAM bit plane (schematic, standard library only).  Writes out/ram_wire_only.svg.
Same electrical design as RAM_LSM.md / gen_mem.py (word thread 1 turn, sense 1 turn, two information windings, 4 wires through each memory core);
only the support differs: no plate, the cores are held by their own wires (stitching) and by spacer sleeves on the word thread.
Dimensions from dims.py (pitch 14 mm, case OD 7, height 2.5, hole 4); the rest is a CHOICE and untested."""
import os
P, OD, H, HOLE = 14.0, 7.0, 2.5, 4.0
o = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(o, exist_ok=True)
W, Hh = 1850, 1020
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" font-family="sans-serif" font-size="14">',
     '<rect width="100%" height="100%" fill="white"/>',
     '<text x="20" y="30" font-size="20" font-weight="bold">Wire-only RAM bit plane (256 cores, 16 x 16): the cores hang on their own wires</text>',
     '<text x="20" y="52">Schematic of the support only; the electrical design is RAM_LSM.md (word thread, sense, two information windings through every memory core). Not simulated or tested.</text>']
C = {"sense": "#1f5fbf", "infoA": "#1b8a3a", "infoB": "#d9730d", "word": "#222222"}
# ---------------- panel A: top view, 4 x 3 cores at 10 px/mm, stitched paths
k = 9.0; ax, ay = 60, 120
s.append(f'<text x="{ax}" y="{ay-30}" font-size="16" font-weight="bold">A. Top view, corner of the plane (sense, information A and B stitched through every core)</text>')
n_c, n_r = 5, 3
def cx(i): return ax + 60 + i * P * k
def cy(j): return ay + 50 + j * P * k
for j in range(n_r):
    for i in range(n_c):
        s.append(f'<circle cx="{cx(i):.0f}" cy="{cy(j):.0f}" r="{OD/2*k:.0f}" fill="#e8e8e8" stroke="#666" stroke-width="1.5"/>')
        s.append(f'<circle cx="{cx(i):.0f}" cy="{cy(j):.0f}" r="{HOLE/2*k:.0f}" fill="white" stroke="#666"/>')
# row j=0 left to right; rows alternate direction at the ends (boustrophedon)
def stitch(j, off, col, up_first):
    """wire along row j: through hole, over the top (solid) to the gap, down the gap, back under (dashed) to the next hole"""
    y = cy(j) + off
    d = []
    for i in range(n_c - 1):
        x0, x1 = cx(i), cx(i + 1)
        gap = (x0 + x1) / 2
        top, bot = ("solid", "dash") if up_first else ("dash", "solid")
        for (xa, xb, kind) in ((x0, gap, top), (gap, x1, bot)):
            da = ' stroke-dasharray="5,4"' if kind == "dash" else ""
            s.append(f'<line x1="{xa:.0f}" y1="{y:.0f}" x2="{xb:.0f}" y2="{y:.0f}" stroke="{col}" stroke-width="2.2"{da}/>')
        s.append(f'<circle cx="{gap:.0f}" cy="{y:.0f}" r="3.5" fill="{col}"/>')   # wire dropping through the gap between cases
    s.append(f'<circle cx="{cx(0):.0f}" cy="{y:.0f}" r="3.5" fill="{col}"/>')
stitch(0, -12, C["sense"], True); stitch(0, 0, C["infoA"], True); stitch(0, 12, C["infoB"], False)
for j in (1, 2):   # other rows: only the sense wire drawn, lighter
    stitch(j, -12, C["sense"], True)
s.append(f'<text x="{cx(n_c-1)+60}" y="{cy(0)-14}" fill="{C["sense"]}">sense: up through the hole, over the top</text>')
s.append(f'<text x="{cx(n_c-1)+60}" y="{cy(0)+4}" fill="{C["infoA"]}">information A: same path, 1.3 mm beside</text>')
s.append(f'<text x="{cx(n_c-1)+60}" y="{cy(0)+22}" fill="{C["infoB"]}">information B: opposite sense (down through the hole)</text>')
s.append(f'<text x="{cx(n_c-1)+60}" y="{cy(0)+48}">solid = over the case top, dashed = under the case,</text>')
s.append(f'<text x="{cx(n_c-1)+60}" y="{cy(0)+66}">dot = wire dropping through the 7 mm gap between cases</text>')
s.append(f'<text x="{cx(n_c-1)+60}" y="{cy(1)+10}">The word thread (black, vertical) is the dot in each hole;</text>')
s.append(f'<text x="{cx(n_c-1)+60}" y="{cy(1)+28}">it is 1 turn through the 8 cores stacked at this x, y.</text>')
s.append(f'<text x="{cx(n_c-1)+60}" y="{cy(2)+10}">At the row end each wire turns round a post and returns</text>')
s.append(f'<text x="{cx(n_c-1)+60}" y="{cy(2)+28}">along the next row (serpentine, 3.6 m per wire).</text>')
for j in range(n_r):
    for i in range(n_c):
        s.append(f'<circle cx="{cx(i):.0f}" cy="{cy(j):.0f}" r="3" fill="{C["word"]}"/>')
# ---------------- panel B: side section of one word column
bx, by = 60, 600
k2 = 12.0
s.append(f'<text x="{bx}" y="{by-60}" font-size="16" font-weight="bold">B. Side section of one word column (select core, then bit planes 1 to 8; three shown)</text>')
cxm = bx + 260
def core_side(ycen, label):
    w, h = OD * k2, H * k2
    s.append(f'<rect x="{cxm-w/2:.0f}" y="{ycen-h/2:.0f}" width="{(w-HOLE*k2)/2:.0f}" height="{h:.0f}" fill="#e8e8e8" stroke="#666"/>')
    s.append(f'<rect x="{cxm+HOLE*k2/2:.0f}" y="{ycen-h/2:.0f}" width="{(w-HOLE*k2)/2:.0f}" height="{h:.0f}" fill="#e8e8e8" stroke="#666"/>')
    s.append(f'<text x="{cxm+w/2+14:.0f}" y="{ycen+5:.0f}">{label}</text>')
ys = [by + 20, by + 20 + P * k2, by + 20 + 2 * P * k2]
labels = ["bit plane 1 (z = 14 mm)", "bit plane 2", "bit plane 3 ... up to plane 8"]
s.append(f'<line x1="{cxm}" y1="{by-30}" x2="{cxm}" y2="{ys[-1]+60}" stroke="{C["word"]}" stroke-width="2"/>')
for y, lab in zip(ys, labels): core_side(y, lab)
for a, b in zip(ys, ys[1:]):   # spacer sleeves
    s.append(f'<rect x="{cxm-7}" y="{a+H*k2/2:.0f}" width="14" height="{b-a-H*k2:.0f}" fill="#f2e3b8" stroke="#a88"/>')
s.append(f'<text x="{cxm+20}" y="{(ys[0]+ys[1])/2+5:.0f}">spacer sleeve (paper or glass tube, 11.5 mm) on the word thread</text>')
for y in ys:   # stitched wires through the hole, wrap over the top and under
    for dx, col in ((-8, C["sense"]), (0, C["infoA"]), (8, C["infoB"])):
        s.append(f'<line x1="{cxm+dx}" y1="{y-H*k2/2-8:.0f}" x2="{cxm+dx}" y2="{y+H*k2/2+8:.0f}" stroke="{col}" stroke-width="1.5"/>')
s.append(f'<text x="{bx}" y="{ys[-1]+90}">Word thread (black) is taut between the top and bottom frame bars (post and clamp). The three stitched wires (blue, green, orange)</text>')
s.append(f'<text x="{bx}" y="{ys[-1]+108}">pass through the hole and wrap over the case and under it at the next gap: each core sits in its own stitch and cannot slide sideways.</text>')
s.append(f'<text x="{bx}" y="{ys[-1]+126}">The spacers fix z, so the column is a string of beads in tension. A touch of shellac at each stitch locks it.</text>')
# ---------------- panel C: whole plane with frame
fx, fy = 1130, 150; ks = 2.7
side = 16 * P * ks
s.append(f'<text x="{fx}" y="{fy-70}" font-size="16" font-weight="bold">C. Whole plane: an open frame, no plate</text>')
s.append(f'<rect x="{fx}" y="{fy}" width="{side+60}" height="{side+60}" fill="none" stroke="#8a6a3a" stroke-width="10"/>')
for j in range(16):
    for i in range(16):
        s.append(f'<circle cx="{fx+30+(i+0.5)*P*ks:.0f}" cy="{fy+30+(j+0.5)*P*ks:.0f}" r="{OD/2*ks:.1f}" fill="#e8e8e8" stroke="#888" stroke-width="0.6"/>')
for j in range(16):   # serpentine, sense only
    y = fy + 30 + (j + 0.5) * P * ks
    s.append(f'<line x1="{fx+12}" y1="{y:.0f}" x2="{fx+side+48}" y2="{y:.0f}" stroke="{C["sense"]}" stroke-width="0.8"/>')
    if j < 15:
        xe = fx + (side + 48 if j % 2 == 0 else 12)
        s.append(f'<path d="M{xe} {y:.0f} q{12 if j%2==0 else -12} {P*ks/2:.0f} 0 {P*ks:.0f}" fill="none" stroke="{C["sense"]}" stroke-width="0.8"/>')
    for xp in (fx + 12, fx + side + 48):
        s.append(f'<circle cx="{xp}" cy="{y:.0f}" r="2.5" fill="#333"/>')
s.append(f'<text x="{fx}" y="{fy+side+90}">Frame: four insulating bars (sealed hardwood, vulcanite or slate), about 245 mm square outside.</text>')
s.append(f'<text x="{fx}" y="{fy+side+108}">Dots on the side bars: row-end posts that the serpentines turn around and are tensioned on.</text>')
s.append(f'<text x="{fx}" y="{fy+side+126}">Top and bottom frame bars of the stack carry the 256 word-thread posts; the 8 bit-plane frames are</text>')
s.append(f'<text x="{fx}" y="{fy+side+144}">spaced 14 mm by four rods, as now. Only the plate between the cores is gone.</text>')
s.append('</svg>')
open(os.path.join(o, "ram_wire_only.svg"), "w").write("\n".join(s))
print("wrote", os.path.join(o, "ram_wire_only.svg"))
