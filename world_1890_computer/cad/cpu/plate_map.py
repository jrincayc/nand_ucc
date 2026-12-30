"""SVG map of the CPU plates: one 16 x 16 grid per plate, a cell coloured by core kind, from out/cpu_cores.csv."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(HERE, "out")
rows = list(csv.DictReader(open(f"{out}/cpu_cores.csv")))
col = {"DLY": "#8fb6e0", "INH": "#e07a5f", "NOT": "#f2a65a", "OR": "#81b29a", "ONE": "#999999", "RDR": "#c9a0dc", "TREE": "#a5d6a7", "INP": "#ffd166",
       "Q": "#7e57c2", "O": "#9575cd", "R": "#b39ddb", "LD": "#5e35b1", "RING": "#d4a373", "STB": "#e6c79c"}
npl = max(int(r["plate"]) for r in rows) + 1
cs, g = 9, 16
W = 6; Hn = (npl + W - 1) // W
pw = cs * g + 14
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W * pw + 10} {Hn * (pw + 14) + 70}" font-family="sans-serif" font-size="9">',
       f'<text x="6" y="14" font-size="12" font-weight="bold">CPU plate map: {len(rows)} cores on {npl} plates (16 x 16, 14 mm pitch); one column per level, 16 levels per plate group</text>']
for p in range(npl):
    ox, oy = 6 + (p % W) * pw, 24 + (p // W) * (pw + 14)
    svg.append(f'<text x="{ox}" y="{oy - 3}">plate {p}</text><rect x="{ox}" y="{oy}" width="{cs * g}" height="{cs * g}" fill="none" stroke="#333"/>')
for r in rows:
    p = int(r["plate"]); ox, oy = 6 + (p % W) * pw, 24 + (p // W) * (pw + 14)
    svg.append(f'<rect x="{ox + int(r["col"]) * cs + 1}" y="{oy + int(r["row"]) * cs + 1}" width="{cs - 2}" height="{cs - 2}" fill="{col[r["kind"]]}"><title>{r["name"]} level {r["level"]}</title></rect>')
ly = 24 + Hn * (pw + 14) + 6
for k, (name, c) in enumerate(col.items()):
    svg.append(f'<rect x="{6 + k * 58}" y="{ly}" width="10" height="10" fill="{c}"/><text x="{20 + k * 58}" y="{ly + 9}">{name}</text>')
svg.append("</svg>")
open(f"{out}/cpu_plate_map.svg", "w").write("\n".join(svg))
print("wrote cpu_plate_map.svg")
