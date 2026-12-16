"""Writes ../wire_routes.txt from /tmp/routes.pkl: one line per routed wire, `id gauge x,y,z x,y,z ...` (whole mm, lathe frame at zc -330, cross slide 0; first and last are the terminal tips)."""
import pickle, math
R = pickle.load(open("/tmp/routes.pkl", "rb"))
lines = []
for w, g, a, b, r in R:
    pts = [tuple(int(round(float(c))) for c in p) for p in r]
    clean = [p for i, p in enumerate(pts) if i == 0 or p != pts[i-1]]
    lines.append(f"{w} {g} " + " ".join(",".join(map(str, p)) for p in clean))
    print(w, round(sum(math.dist(clean[i], clean[i+1]) for i in range(len(clean)-1))), "mm,", len(clean), "points")
open("../wire_routes.txt", "w").write("\n".join(lines)+"\n")
