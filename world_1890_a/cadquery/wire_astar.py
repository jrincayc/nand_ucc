"""A* router for the sampled wires (README step 86). Reads /tmp/scene.pkl; prints and writes ../wire_routes.txt (corner points, mm)."""
import pickle, heapq, math, sys
import numpy as np
G = 2.5          # grid, mm
SC = pickle.load(open("/tmp/scene.pkl", "rb"))
BB, MESH = SC["bb"], SC["mesh"]
def _maxedge(v, tr):
    a, b, c = v[tr[:, 0]], v[tr[:, 1]], v[tr[:, 2]]
    return max(np.linalg.norm(b-a, axis=1).max(), np.linalg.norm(c-b, axis=1).max(), np.linalg.norm(a-c, axis=1).max())
BIG = {k for k, (v, tr) in MESH.items() if _maxedge(v, tr) > 120}     # long plain items (bars, plates, saddle, pan): their whole bounding box blocks

def terminals():
    def top(k, i):                                   # stud row on a module's bottom face, k-th of arm+, arm-, clutch, pulse
        return i
    t = {}
    # turret modules: studs on the +z end face z -263, y 135
    t["idx_module.arm-"] = (119, 135, -259); t["clp_module.arm-"] = (34, 135, -259)
    b = BB["sel_contact3_30"]; t["sel_bank.pos1.sense"] = (b[0]-1.0, (b[2]+b[3])/2, (b[4]+b[5])/2)       # lug on the screw head, 1 mm clear of it
    t["x_module.pulse"] = (-230, -70, -286)
    order = ("arm+", "arm-", "clutch", "pulse")
    def row(mod, x, ybot, z0):
        for k, n in enumerate(order):
            t[f"{mod}.{n}"] = (x, ybot-4, z0+15*k)
    row("sh_a_module", -140, -200, 548); row("sh_s_module", 250, -225, 422)
    row("crank_module", -162, -227, 66); row("pk_module", 186, -212, -105)
    t["sh_s.home_leaf"] = (234.6, -173.8, 250)
    for i in range(40):
        t[f"junction.s{i:02d}"] = ((-115+10*i) if i < 30 else (250+10*(i-30)), -220, 288)
    return t

NORMAL = {"idx_module": (0, 0, 1), "clp_module": (0, 0, 1), "sel_bank": (0, 0.5, 0.866), "x_module": (0, 0, 1), "sh_a_module": (0, -1, 0),
          "sh_s_module": (0, -1, 0), "crank_module": (0, -1, 0), "pk_module": (0, -1, 0), "sh_s": (0, -1, 0), "junction": (0, 1, 0)}
def lead(name):
    return 12 if name.startswith('sel_bank') else 6 if name.split('.')[0] in ('sh_a_module', 'sh_s_module', 'crank_module', 'pk_module', 'sh_s') else 10
LEAD = 10.0                                       # straight stub off each terminal before the routed part

def grid_for(p, q, pad=40):
    lo = np.minimum(p, q)-pad; hi = np.maximum(p, q)+pad
    lo = np.floor(lo/G)*G; n = np.ceil((hi-lo)/G).astype(int)+1
    return lo, n

def occupancy(lo, n):
    occ = np.zeros(n, bool); hi = lo+n*G
    for k, (v, tr) in MESH.items():
        b = BB[k]
        if b[0] > hi[0] or b[1] < lo[0] or b[2] > hi[1] or b[3] < lo[1] or b[4] > hi[2] or b[5] < lo[2]:
            continue
        if k in BIG:
            i0 = np.maximum(np.floor((np.array(b[0::2])-lo)/G).astype(int), 0); i1 = np.minimum(np.floor((np.array(b[1::2])-lo)/G).astype(int), n-1)
            if np.all(i1 >= i0): occ[i0[0]:i1[0]+1, i0[1]:i1[1]+1, i0[2]:i1[2]+1] = True
            continue
        a, bb_, c = v[tr[:, 0]], v[tr[:, 1]], v[tr[:, 2]]
        # keep only triangles in the region, then split any with an edge over 3 mm until every edge is short
        keep = np.all((np.maximum(np.maximum(a, bb_), c) >= lo) & (np.minimum(np.minimum(a, bb_), c) <= hi), axis=1)
        a, bb_, c = a[keep], bb_[keep], c[keep]
        while len(a):
            e = np.maximum(np.maximum(np.linalg.norm(bb_-a, axis=1), np.linalg.norm(c-bb_, axis=1)), np.linalg.norm(a-c, axis=1))
            big = e > 3.0
            if not big.any(): break
            A, B, C = a[big], bb_[big], c[big]
            ab, bc, ca = (A+B)/2, (B+C)/2, (C+A)/2
            a, bb_, c = a[~big], bb_[~big], c[~big]
            na = np.concatenate([A, ab, ca, ab]); nb = np.concatenate([ab, B, bc, bc]); nc = np.concatenate([ca, bc, C, ca])
            kp = np.all((np.maximum(np.maximum(na, nb), nc) >= lo) & (np.minimum(np.minimum(na, nb), nc) <= hi), axis=1)   # prune what lies outside the region
            a = np.concatenate([a, na[kp]]); bb_ = np.concatenate([bb_, nb[kp]]); c = np.concatenate([c, nc[kp]])
        if not len(a): continue
        pts = np.concatenate([a, bb_, c, (a+bb_)/2, (bb_+c)/2, (c+a)/2, (a+bb_+c)/3])
        idx = np.floor((pts-lo)/G).astype(int)
        good = np.all((idx >= 0) & (idx < n), axis=1); idx = idx[good]
        occ[idx[:, 0], idx[:, 1], idx[:, 2]] = True
    yc = lo[1]+(np.arange(n[1])+0.5)*G
    occ[:, yc < -238.0, :] = True                    # the bench top at y -240 (no solid in the model)
    d = occ.copy()                                    # inflate by one cell (2.5 mm): wire radius 0.9 plus clearance
    for ax in range(3):
        for sh in (1, -1):
            d |= np.roll(occ, sh, axis=ax)
    return d

def astar(occ, s, g):
    n = occ.shape; occ = occ.copy(); occ[s] = False; occ[g] = False
    h = lambda c: abs(c[0]-g[0])+abs(c[1]-g[1])+abs(c[2]-g[2])
    pq = [(h(s), 0, s, None)]; seen = {}
    best = {s: 0}
    while pq:
        f, gc, c, par = heapq.heappop(pq)
        if c in seen: continue
        seen[c] = par
        if c == g:
            path = [c]
            while seen[path[-1]] is not None: path.append(seen[path[-1]])
            return path[::-1]
        for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            q = (c[0]+d[0], c[1]+d[1], c[2]+d[2])
            if not (0 <= q[0] < n[0] and 0 <= q[1] < n[1] and 0 <= q[2] < n[2]) or occ[q] or q in seen: continue
            ng = gc+1
            if ng < best.get(q, 1e9):
                best[q] = ng; heapq.heappush(pq, (ng+h(q), ng, q, c))
    return None

def los(occ, a, b):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); k = max(2, int(L*2)+1)
    for t in np.linspace(0, 1, k):
        p = np.floor(a+(b-a)*t+0.5).astype(int)
        if occ[tuple(p)]: return False
    return True

def route(p, q):
    p, q = np.array(p, float), np.array(q, float)
    lo, n = grid_for(p, q, 100); occ = occupancy(lo, n)
    cell = lambda x: tuple(np.clip(np.floor((x-lo)/G).astype(int), 0, n-1))
    s, g = cell(p), cell(q)
    path = astar(occ, s, g)
    if path is None: return None
    o2 = occ.copy(); o2[s] = False; o2[g] = False
    pts = [path[0]]; i = 0
    while i < len(path)-1:
        j = len(path)-1
        while j > i+1 and not los(o2, path[i], path[j]): j -= 1
        pts.append(path[j]); i = j
    return [tuple(np.round(lo+(np.array(c)+0.5)*G)) for c in pts]

if __name__ == "__main__":
    T = terminals()
    wires = {l.split()[0]: l.split() for l in open("../wires.txt")}
    out = []
    for w in sys.argv[1:]:
        _, g, a, b, l = wires[w]
        na, nb = (np.array(NORMAL[x.split(".")[0]]) for x in (a, b))
        pa, pb = np.array(T[a]), np.array(T[b])
        r = route(pa+na*lead(a), pb+nb*lead(b))
        if r: r = [tuple(pa)]+r+[tuple(pb)]
        print(w, a, b, "est", l, "->", None if r is None else (len(r), round(sum(math.dist(r[i], r[i+1]) for i in range(len(r)-1)))), flush=True)
        if r: out.append((w, g, T[a], T[b], r))
    pickle.dump(out, open("/tmp/routes.pkl", "wb"))
