# Compare volume, bounding box and validity with the OpenSCAD renders.
import importlib, math, struct, subprocess, sys, re, time
import cadquery as cq
def stl_volume(path):
    v, tri = 0.0, []
    for line in open(path):
        s = line.split()
        if s and s[0] == "vertex":
            tri.append([float(x) for x in s[1:]])
            if len(tri) == 3:
                a, b, c = tri; tri = []
                v += (a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0]))/6
    return v
for name in ["spindle", "cross_slide", "lead_screw"]:
    t = time.time()
    s = importlib.import_module("parts."+name).part.val()
    bb = s.BoundingBox()
    n = len(importlib.import_module("parts."+name).part.solids().vals())
    print(name, "valid", s.isValid(), "solids", n, "volume %.0f" % s.Volume(),
          "bbox %.2f %.2f %.2f" % (bb.xlen, bb.ylen, bb.zlen), "%.0fs" % (time.time()-t))
    if name != "lead_screw":
        subprocess.run(["openscad", "-o", f"/tmp/{name}_cmp.stl", f"../parts/{name}.scad"], capture_output=True)
        # raise facet count: patched copy
        src = open(f"../parts/{name}.scad").read()
        src = re.sub(r"\$fn = \d+;", "$fn = 360;", src).replace("../lib/", sys.path[0]+"/../lib/")
        open(f"/tmp/{name}_hi.scad", "w").write(src)
        subprocess.run(["openscad", "-o", f"/tmp/{name}_cmp.stl", f"/tmp/{name}_hi.scad"], check=True, capture_output=True)
        print("  openscad volume %.0f" % stl_volume(f"/tmp/{name}_cmp.stl"))
# analytic threaded-section volume, to check the sweep (key slot not subtracted)
d, p, h, L = 20, 4, 2.25, 520
r0, r1 = d/2-h, d/2
crest = 0.366; root = crest + 2*h*math.tan(math.radians(15))/p
N = 100000; acc = 0
for i in range(N):
    x = abs((i+0.5)/N - 0.5)
    r = r1 if x <= crest/2 else r0 if x >= root/2 else r1 - h*(x-crest/2)/(root/2-crest/2)
    acc += math.pi*r*r
z = 40 + L
journals = math.pi*7.5**2*(40+60)
print("lead screw analytic (before key slot) %.0f" % (acc/N*L + journals))
