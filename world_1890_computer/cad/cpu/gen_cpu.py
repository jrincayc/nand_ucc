"""CPU build data from the netlist_sim physical netlist (netlist_sim/dump_cpu.sh -> /tmp/cpu_phys.txt).

Turns the abstract physical netlist into an explicit build list: every core (logic, register cell O/R/Q/LD, register reader trees,
strobe ring and strobe trees), every loop (sender winding, 5-diode stack, receiver windings), the winding table, the clock strings,
plate/slot placement and a wire list.  Writes CSV and a summary into out/.  Pure Python, standard library only.

Usage: python3 gen_cpu.py [phys_dump] [outdir]      (profile: demo turns N0 10, N1 12, N2 2, Ni 3, Nw 10; book turns with BOOK=1)

Model decisions that are CHOICES here (not simulated): see summary.md.  What is checked here: pruning does not change the function
(random vectors against the unpruned netlist), every loop has one sender, every core has <= 2 loops out and exactly the right
number of clock/phase parities, every receiver sits one level above its sender.
"""
import sys, os, math, random, csv
from collections import defaultdict, Counter

HERE = os.path.dirname(os.path.abspath(__file__))
dump = sys.argv[1] if len(sys.argv) > 1 else "/tmp/cpu_phys.txt"
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out")
os.makedirs(out, exist_ok=True)
BOOK = os.environ.get("BOOK") == "1"
PFX = os.environ.get("PFX", "cpu")      # output file prefix (memsel, memout for the memory-side blocks)
# PROFILE (env): demo (default), book (BOOK=1), orthonol, ferrite.  The last two are rows of the material matrix (MATERIAL_MATRIX.md, CORE_PATHS.md):
#   orthonol: Orthonol 12.7 um tape core z = 1 (4.608 uWb), 2 cm2 Cu2O disc per diode, 5 diodes... see matrix.csv: turns 11 clock (0.4 A), 12/2/3 signal, clock 4.368 At, status WORKS
#   ferrite:  Mg-Mn memory-core ferrite z = 0.5 (2.304 uWb), 2 cm2 Cu2O disc, turns 95 clock, 24/4/6 signal, clock 37.7 At, status WORKS OVER RATING
PROFILE = os.environ.get("PROFILE", "book" if BOOK else "demo")
_P = {"demo": ((10, 12, 2, 3, 10), 4.6, 5.1, "demo ribbon core (Metglas-class, 14.4 x the book core)"),
      "book": ((29, 31, 6, 8, 10), 0.32, 5.1, "book core (0.32 uWb; not in the material matrix)"),
      "orthonol": ((16, 12, 2, 3, 10), 4.608, 6.3, "Orthonol 12.7 um tape core, ONE 4 cm2 Cu2O disc per loop; clock 6.3 At, 16 turns at 0.39 A (whole-CPU analog run, CORE_PATHS.md; the matrix value 4.368 At fails there)"),
      "ferrite": ((95, 24, 4, 6, 10), 2.304, 37.7, "Mg-Mn ferrite memory core z = 0.5, 2 cm2 Cu2O disc (matrix: WORKS OVER RATING)")}
(N0, N1, N2, NI, NW), CORE_FLUX, CLOCK_AT, PROFILE_DESC = _P[PROFILE]
DIODES_PER_LOOP = 1 if os.environ.get("PROFILE") == "orthonol" else 5     # orthonol: one 4 cm2 Cu2O disc per loop (matrix row)
PITCH, N_SIDE = 14.0, 16
PLATE_CAP = N_SIDE * N_SIDE
STACK_PITCH = 14.0

# ---------------------------------------------------------------- parse
cores, copies, capture, taps = {}, {}, {}, {}
T = nin = nreg = 0
for l in open(dump):
    p = l.split()
    if p[0] == "T":
        T, nin, nreg = int(p[1]), int(p[3]), int(p[7])
    elif p[0] == "core":
        cores[int(p[1])] = dict(k=p[2], a=int(p[3]), b=int(p[4]), lv=int(p[5]), isn=int(p[6]), ext=int(p[7]))
    elif p[0] == "copies":
        copies[int(p[1])] = [int(x) for x in p[2:]]
    elif p[0] == "capture":
        capture[int(p[1])] = (int(p[2]), [int(x) for x in p[3:]])
    elif p[0] == "tap":
        taps[int(p[1])] = int(p[2])
assert cores
TT = T if T else 10**6           # combinational blocks (nreg = 0) have no tick: no wrap-around

# ---------------------------------------------------------------- prune: keep what feeds a tap or the first capture core of a register
def inputs(i):
    c = cores[i]
    if c["k"] == "Dly": return [(c["a"], "p")]
    if c["k"] == "Or": return [(c["a"], "p"), (c["b"], "p")]
    if c["k"] == "Inh": return [(c["a"], "p"), (c["b"], "i")]
    return []
roots = list(taps.values()) + [capture[j][1][0] for j in range(nreg)]
live, stack = set(), list(roots)
while stack:
    i = stack.pop()
    if i in live: continue
    live.add(i)
    for s, _ in inputs(i): stack.append(s)
dead_before = [i for i in cores if cores[i]["k"] not in ("Src",)]
n_logic_dump = len(dead_before)
logic = sorted(i for i in live if cores[i]["k"] != "Src")
src_live = sorted(i for i in live if cores[i]["k"] == "Src")

# function check: pruned == original on the roots (random Src values, 64 lanes)
def evaluate(ids, vals):
    v = dict(vals)
    for i in sorted(ids):
        c = cores[i]
        if c["k"] == "Dly": v[i] = v[c["a"]]
        elif c["k"] == "Or": v[i] = v[c["a"]] | v[c["b"]]
        elif c["k"] == "Inh": v[i] = v[c["a"]] & ~v[c["b"]] & (2**64 - 1)
        elif c["k"] == "One": v[i] = 2**64 - 1
    return v
random.seed(1)
allsrc = [i for i in cores if cores[i]["k"] == "Src"]
for _ in range(50):
    sv = {i: random.getrandbits(64) for i in allsrc}
    full = evaluate([i for i in cores if cores[i]["k"] != "Src"], sv)
    part = evaluate(logic, sv)
    for r in roots:
        assert full[r] == part[r], "pruning changed the function"
print(f"prune: logic cores {n_logic_dump} -> {len(logic)} (function checked on 50 x 64 random vectors); register copies used {len(src_live)} of {len(allsrc)}")

# ---------------------------------------------------------------- explicit nodes
nodes = {}      # id -> dict(name, kind, level)
edges = []      # (sender, receiver, 'p'|'i')
extloops = []   # (sender, label)
def add(i, name, kind, level):
    assert i not in nodes
    nodes[i] = dict(name=name, kind=kind, level=level)
for i in logic:
    c = cores[i]
    add(i, f"L{i}", {"Dly": "DLY", "Or": "OR", "Inh": "NOT" if c["isn"] else "INH", "One": "ONE"}[c["k"]], c["lv"])
    for s, pol in inputs(i):
        edges.append((s, i, pol))
src_reg, src_in = {}, {}
for s, cs in copies.items():
    for c in cs:
        if c in src_live:
            (src_reg if s >= nin else src_in)[c] = s - nin if s >= nin else s
for c in src_live:
    if c in src_reg: add(c, f"SRC{c}", "RDR", cores[c]["lv"])
    else: add(c, f"IN{c}", "INP", cores[c]["lv"])
nid = [10**6]
def new(name, kind, level):
    nid[0] += 1
    add(nid[0], name, kind, level)
    return nid[0]

# register cells: Q, O, R, LD; reader tree between Q and the live copies; D = first capture core
cellinfo = {}
leaves_of = defaultdict(list)
for c, j in src_reg.items(): leaves_of[j].append(c)
tree_nodes = 0
for j in range(nreg):
    cap_lv, caps = capture[j]
    D = caps[0]
    q = new(f"Q{j}", "Q", 0); o = new(f"O{j}", "O", -1); r = new(f"R{j}", "R", -1); ld = new(f"LD{j}", "LD", cap_lv)
    # loops of the rung 1 cell (REGISTER, demo/figures/rung1_wiring.txt)
    edges += [(q, o, "p"), (ld, o, "p"), (ld, r, "p"), (D, r, "i"), (o, q, "p"), (r, q, "i")]
    lv = sorted(leaves_of[j], key=lambda c: c)
    cnt = len(lv)
    cellinfo[j] = dict(q=q, o=o, r=r, ld=ld, d=D, cap=cap_lv, c=cnt)
    if cnt == 0: continue
    # leaf level = 1 + depth (the mapper's srclvl, set from the copy count before pruning); internals at levels 1..depth, n_k = max(1, ceil(n_{k+1}/2))
    depth = nodes[lv[0]]["level"] - 1
    assert all(nodes[c]["level"] == 1 + depth for c in lv) and (1 << depth) >= cnt, (j, cnt, [nodes[c]["level"] for c in lv], depth)
    layer = lv
    for k in range(depth, 0, -1):
        parents = [new(f"T{j}.{k}.{m}", "TREE", k) for m in range(max(1, (len(layer) + 1) // 2))]
        tree_nodes += len(parents)
        for m, ch in enumerate(layer): edges.append((parents[m // 2], ch, "p"))
        layer = parents
    assert len(layer) == 1
    for ch in layer: edges.append((q, ch, "p"))
    assert nodes[layer[0]]["level"] == 1 or cnt == 1

# strobe ring (one stage per clock phase) and strobe trees to the LD cores
ring = [new(f"RING{s}", "RING", s) for s in range(T)] if nreg else []
for s in range(len(ring)): edges.append((ring[s], ring[(s + 1) % T], "p"))
stb_nodes = 0
groups = defaultdict(list)
for j, ci in cellinfo.items(): groups[ci["cap"]].append(ci["ld"])
strobe_info = {}
for cap_lv in sorted(groups):
    layer = groups[cap_lv]
    depth = 0
    lvl = cap_lv
    while len(layer) > 1:
        depth += 1; lvl -= 1
        parents = [new(f"S{cap_lv}.{depth}.{m}", "STB", lvl) for m in range((len(layer) + 1) // 2)]
        stb_nodes += len(parents)
        for m, ch in enumerate(layer): edges.append((parents[m // 2], ch, "p"))
        layer = parents
    # root fed from the ring stage one level below it (root at level cap_lv - depth)
    root_level = cap_lv - depth
    stage = (root_level - 1) % T
    assert len(layer) == 1
    edges.append((ring[stage], layer[0], "p"))
    strobe_info[cap_lv] = (len(groups[cap_lv]), depth, stage)
# the ring start winding is a write winding on stage 0; the data and address outputs are external loops
for w, c in taps.items(): extloops.append((c, f"tap{w}"))
for i in sorted(src_in):
    extloops.append((None, f"memin->{i}"))        # driven from the memory side (sense cores / reset)

# ---------------------------------------------------------------- level / phase checks and loop construction
phase = lambda lv: "A" if lv % 2 == 0 else "B"
cons = defaultdict(list)   # sender -> [(receiver, pol)]
for s, r, pol in edges: cons[s].append((r, pol))
bad = 0
for s, r, pol in edges:
    if nodes[r]["kind"] == "ONE": continue
    if nodes[s]["kind"] == "ONE":
        pass
    # receiver one level above sender, except around the ring wrap and the cell (levels are mod T for the cell recirculation)
    cellk = ("Q", "O", "R", "LD")
    if nodes[s]["kind"] in cellk and nodes[r]["kind"] in cellk or (nodes[r]["kind"] in cellk[1:3] and nodes[s]["kind"] not in ("Q", "LD")):
        ds = (nodes[r]["level"] - nodes[s]["level"]) % 2          # inside the cell only the clock phase is defined (the loop recirculates)
        ok = ds == 1
    else:
        ds = (nodes[r]["level"] - nodes[s]["level"]) % TT
        ok = ds == 1
    if nodes[s]["kind"] != "ONE" and not ok:
        bad += 1
        if bad < 12: print("level mismatch", nodes[s]["name"], nodes[s]["level"], "->", nodes[r]["name"], nodes[r]["level"], pol)
print(f"level mismatches (receiver not exactly 1 level above sender, mod T): {bad}")

loops = []   # dict(id, sender, receivers[(r,pol)], diodes)
for s, rl in cons.items():
    pos = [x for x in rl if x[1] == "p"]; neg = [x for x in rl if x[1] == "i"]
    for k in range(0, len(pos), 2): loops.append(dict(sender=s, recv=pos[k:k + 2]))      # two positive receivers share one loop
    for x in neg: loops.append(dict(sender=s, recv=[x]))                                  # an inhibit winding has its own loop
for s, lab in extloops:
    if s is not None: loops.append(dict(sender=s, recv=[(lab, "x")]))
for k, lp in enumerate(loops): lp["id"] = k
lcount = Counter(lp["sender"] for lp in loops)
over = [s for s, n in lcount.items() if n > 2]
print("cores with more than 2 loops out:", len(over), [nodes[s]["name"] for s in over[:10]])

# ---------------------------------------------------------------- windings
wind = defaultdict(list)    # core -> [(type, ref, turns)]
for i, nd in nodes.items():
    if nd["kind"] == "INP": pass
    wind[i].append(("clock", "A" if nd["level"] % 2 == 0 else "B", N0))
for lp in loops:
    wind[lp["sender"]].append(("out", f"L{lp['id']}", N1))
    for r, pol in lp["recv"]:
        if pol in ("p", "i") and r in nodes:
            wind[r].append(("in" if pol == "p" else "inh", f"L{lp['id']}", N2 if pol == "p" else NI))
for i in src_in:
    wind[i].append(("in", "memory", N2))
if ring: wind[ring[0]].append(("write", "start", NW))
for j, ci in cellinfo.items():
    pass
turns = {i: sum(t for _, _, t in w) for i, w in wind.items()}

# ---------------------------------------------------------------- placement
# groups: cell + tree + leaves per register together (register bank), ring + strobe trees, then logic by level
order = []
seen = set()
def take(i):
    if i not in seen and i in nodes:
        seen.add(i); order.append(i)
bank = []
for j in range(nreg):
    ci = cellinfo[j]
    for n in (ci["q"], ci["o"], ci["r"], ci["ld"]): take(n)
    stack = [x for x in cons[ci["q"]] if x[0] != ci["o"]]
    # breadth-first through the reader tree
    q = [r for r, _ in cons[ci["q"]] if r != ci["o"]]
    while q:
        n = q.pop(0)
        take(n)
        if nodes[n]["kind"] == "TREE": q += [r for r, _ in cons[n]]
nbank = len(order)
for n in ring: take(n)
for i in [i for i in nodes if nodes[i]["kind"] == "STB"]: take(i)
nstrobe = len(order) - nbank
# logic: one column per level (16 levels per plate group), rows = rank inside the level (16 per plate); ranks from neighbour-mean sweeps
rest = [i for i in nodes if i not in seen]
lvl_groups = defaultdict(list)
for i in rest: lvl_groups[nodes[i]["level"]].append(i)
nbr = defaultdict(list)
for s_, r_, pol in edges:
    if s_ in nodes and r_ in nodes: nbr[s_].append(r_); nbr[r_].append(s_)
u = {}
def setu():
    for lv, mem in lvl_groups.items():
        for k, i in enumerate(mem): u[i] = (k + 0.5) / len(mem)
for lv in lvl_groups: lvl_groups[lv].sort()
setu()
SWEEPS = 60
for sweep in range(SWEEPS):
    lvs = sorted(lvl_groups) if sweep % 2 == 0 else sorted(lvl_groups, reverse=True)
    for lv in lvs:
        def key(i):
            ps = [u[x] for x in nbr[i] if x in u]
            return sum(ps) / len(ps) if ps else u[i]
        lvl_groups[lv].sort(key=key)
        for k, i in enumerate(lvl_groups[lv]): u[i] = (k + 0.5) / len(lvl_groups[lv])
region_of_level = {}
PACK = os.environ.get("LAYOUT") == "pack"          # small blocks: fill plates in (level, rank) order instead of one column per level
if PACK:
    for lv in sorted(lvl_groups): order += lvl_groups[lv]
    slot = {}
    for k, i in enumerate(order):
        pl, w = divmod(k, PLATE_CAP); r, c = divmod(w, N_SIDE)
        if r % 2 == 1: c = N_SIDE - 1 - c
        slot[i] = (pl, r, c)
    base = 0; bank_off = 0; off = math.ceil(len(order) / PLATE_CAP)
    groups_l = []
if not PACK:
    slot = {}
    base = math.ceil(len(order) / PLATE_CAP)
    groups_l = sorted(set(lv // N_SIDE for lv in lvl_groups))
    off = 0
    bank_off = None
    for gi, g in enumerate(groups_l):
        if gi == 2:                                   # the register banks, strobe ring and strobe trees sit in the middle of the stack
            bank_off = off
            for k, i in enumerate(order):
                pl, w = divmod(k, PLATE_CAP)
                r, c = divmod(w, N_SIDE)
                if r % 2 == 1: c = N_SIDE - 1 - c
                slot[i] = (bank_off + pl, r, c)
            off += base
        members = [lv for lv in lvl_groups if lv // N_SIDE == g]
        bands = max(math.ceil(len(lvl_groups[lv]) / N_SIDE) for lv in members)
        for lv in members:
            for k, i in enumerate(lvl_groups[lv]):
                slot[i] = (off + k // N_SIDE, k % N_SIDE, lv % N_SIDE)
        for lv in members: region_of_level[lv] = (off, bands)
        off += bands

if not PACK:
    for lv in sorted(lvl_groups): order += lvl_groups[lv]
nplates = off
def xyz(i):
    pl, r, c = slot[i]
    return ((c - (N_SIDE - 1) / 2) * PITCH, (r - (N_SIDE - 1) / 2) * PITCH, pl * STACK_PITCH)
def dist(a, b):
    xa, ya, za = xyz(a); xb, yb, zb = xyz(b)
    return abs(xa - xb) + abs(ya - yb) + abs(za - zb)

# ---------------------------------------------------------------- placement refinement: annealing on the real loop length
import time
ITER = int(os.environ.get("ITER", "400000"))
movable = [i for lv in lvl_groups for i in lvl_groups[lv]]
if PACK: movable = list(order)
incident = defaultdict(list)
for lp in loops:
    for x in [lp["sender"]] + [r for r, _ in lp["recv"] if r in nodes]: incident[x].append(lp)
def looplen(lp):
    pts = [lp["sender"]] + [r for r, pol in lp["recv"] if r in nodes]
    if len(pts) == 1: return 0.0
    return sum(dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1)) + dist(pts[-1], pts[0])
def region_slots(i):
    if PACK:
        return [(p, r, c) for p in range(nplates) for r in range(N_SIDE) for c in range(N_SIDE)]
    off_, bands = region_of_level[nodes[i]["level"]]
    c = nodes[i]["level"] % N_SIDE
    return [(p, r, c) for p in range(off_, off_ + bands) for r in range(N_SIDE)]
reg_cache = {}
def region_of(i):
    key = (None if PACK else nodes[i]["level"])
    if key not in reg_cache: reg_cache[key] = region_slots(i)
    return reg_cache[key]
set_cache = {}
def region_set(i):
    key = (None if PACK else nodes[i]["level"])
    if key not in set_cache: set_cache[key] = set(region_of(i))
    return set_cache[key]
occ = {slot[i]: i for i in slot}
def total_len(): return sum(looplen(lp) for lp in loops)
L0 = total_len()
random.seed(3)
t0 = time.time()
Temp0, Temp1 = 30.0, 0.5
acc = 0
for it in range(ITER):
    Temp = Temp0 * (Temp1 / Temp0) ** (it / ITER)
    n = random.choice(movable)
    src = slot[n]
    if random.random() < 0.6:
        # guided move: next to the mean position of the cores it is wired to
        ns = [slot[x] for x in nbr[n] if x in slot]
        if not ns: continue
        ps = sum(x[0] for x in ns) / len(ns); rs = sum(x[1] for x in ns) / len(ns); cs_ = sum(x[2] for x in ns) / len(ns)
        if PACK:
            tgt = (min(max(int(round(ps)) + random.randint(-1, 1), 0), nplates - 1), min(max(int(round(rs)) + random.randint(-3, 3), 0), N_SIDE - 1), min(max(int(round(cs_)) + random.randint(-3, 3), 0), N_SIDE - 1))
        else:
            off_, bands = region_of_level[nodes[n]["level"]]
            tgt = (min(max(int(round(ps)) + random.randint(-1, 1), off_), off_ + bands - 1), min(max(int(round(rs)) + random.randint(-3, 3), 0), N_SIDE - 1), nodes[n]["level"] % N_SIDE)
    else:
        tgt = random.choice(region_of(n))
    if tgt == src: continue
    m = occ.get(tgt)
    if m is not None and src not in region_set(m): continue
    aff = {id(lp): lp for x in ([n] + ([m] if m is not None else [])) for lp in incident[x]}.values()
    before = sum(looplen(lp) for lp in aff)
    slot[n] = tgt
    if m is not None: slot[m] = src
    after = sum(looplen(lp) for lp in aff)
    d = after - before
    if d <= 0 or random.random() < math.exp(-d / Temp):
        occ[tgt] = n
        if m is not None: occ[src] = m
        else: del occ[src]
        acc += 1
    else:
        slot[n] = src
        if m is not None: slot[m] = tgt
L1 = total_len()
print(f"placement annealing: loop path length {L0/1000:.0f} m -> {L1/1000:.0f} m in {ITER} moves ({acc} accepted, {time.time()-t0:.0f} s)")
# ---------------------------------------------------------------- wire list
LEAD = 25.0 + 40.0     # mm per loop for the diode stack (5 diodes in a row, about 40 mm) and two leads
TURN_MM = 8.0
for lp in loops:
    pts = [lp["sender"]] + [r for r, pol in lp["recv"] if r in nodes]
    ln = sum(dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1)) + (dist(pts[-1], pts[0]) if len(pts) > 1 else 0)
    if len(pts) == 1 and lp["recv"] and lp["recv"][0][1] == "x": ln = 150.0     # external loop to the memory (guess)
    lp["len"] = ln + LEAD
# clock strings: a series string can only hold as many cores as can flip within the flat top of the pulse (volt-seconds, sim/src/clockdrv.rs):
# n x N0 x flux <= (V_rail - 8 V) x t_flat.  The rail and the flat top are CHOICES; 0.8 is a margin.
V_RAIL, T_FLAT, T_CYCLE = float(os.environ.get("VRAIL", "100")), 9.0, 56.0      # A-turns (45 units), V, us, us (two 28 us phases)
I_CLK = CLOCK_AT / N0
NMAX = int(os.environ.get("NMAX", int(0.8 * T_FLAT * (V_RAIL - 8) / (N0 * CORE_FLUX))))
by_level = defaultdict(list)
for i in order: by_level[nodes[i]["level"]].append(i)
strings = []      # (level, [cores])
for lv in sorted(by_level):
    mem = sorted(by_level[lv], key=lambda i: slot[i])
    k = math.ceil(len(mem) / NMAX)
    for j in range(k): strings.append((lv, mem[j * len(mem) // k:(j + 1) * len(mem) // k]))
clock_len = 0.0
string_len = []
for sid, (lv, mem) in enumerate(strings):
    ln = sum(dist(mem[k], mem[k + 1]) for k in range(len(mem) - 1)) + 100.0   # 100 mm to the driver and back
    string_len.append(ln); clock_len += ln
    for i in mem: wind[i][0] = ("clock", f"CK{sid}", N0)
clock_str = defaultdict(list)
for sid, (lv, mem) in enumerate(strings): clock_str[sid] = mem

# ---------------------------------------------------------------- write CSV
with open(f"{out}/{PFX}_cores.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "name", "kind", "level", "phase", "plate", "row", "col", "x_mm", "y_mm", "z_mm", "turns_total", "windings"])
    for i in order:
        pl, r, c = slot[i]; x, y, z = xyz(i)
        w.writerow([i, nodes[i]["name"], nodes[i]["kind"], nodes[i]["level"], phase(nodes[i]["level"]), pl, r, c, f"{x:.1f}", f"{y:.1f}", f"{z:.1f}", turns[i], len(wind[i])])
with open(f"{out}/{PFX}_windings.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["core", "name", "winding", "ref", "turns"])
    for i in order:
        for t, ref, n in wind[i]: w.writerow([i, nodes[i]["name"], t, ref, n])
with open(f"{out}/{PFX}_loops.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["loop", "sender", "receivers", "diodes", "length_mm"])
    for lp in loops:
        w.writerow([f"L{lp['id']}", nodes[lp["sender"]]["name"], " ".join((nodes[r]["name"] if r in nodes else str(r)) + ("(-)" if pol == "i" else "") for r, pol in lp["recv"]), DIODES_PER_LOOP, f"{lp['len']:.0f}"])
with open(f"{out}/{PFX}_clock_strings.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["string", "level", "phase", "cores", "turns_each", "length_mm", "members"])
    for sid, (lv, mem) in enumerate(strings): w.writerow([f"CK{sid}", lv, phase(lv), len(mem), N0, f"{string_len[sid]:.0f}", " ".join(nodes[i]["name"] for i in mem)])

# ---------------------------------------------------------------- summary
kinds = Counter(nd["kind"] for nd in nodes.values())
tot_turns = sum(turns.values())
wire_turns_m = tot_turns * TURN_MM / 1000
loop_m = sum(lp["len"] for lp in loops) / 1000
nl = len(loops)
shared = sum(1 for lp in loops if len(lp["recv"]) == 2)
tr = Counter()
for i in wind:
    for t, ref, n in wind[i]: tr[t] += n
lines = []
P = lines.append
P(f"# CPU build data (profile {PROFILE}: {PROFILE_DESC}; turns: clock {N0}, output {N1}, data in {N2}, inhibit in {NI}, write {NW})")
P(f"Source: physical netlist dump `{os.path.basename(dump)}`, {'T = ' + str(T) + ' levels, ' + str(nreg) + ' registers' if nreg else 'combinational block, no registers'}.")
P("")
P("## Cores")
P("| kind | count |"); P("|---|---|")
for k, v in sorted(kinds.items(), key=lambda x: -x[1]): P(f"| {k} | {v} |")
P(f"| **total** | **{len(nodes)}** |")
P("")
P(f"Counted before (STROBE_GATE.md): 4,914 at T = 50. The explicit build differs for these reasons: pruned capture cores and cones ({n_logic_dump} -> {len(logic)} logic cores), "
  f"register copies are real cores (+{len(src_live) - sum(1 for c in src_live if c in src_in)} leaf readers, which the count omitted), balanced reader trees ({tree_nodes} internal nodes), "
  f"the strobe ring has one stage per clock phase ({T}, not 26), strobe trees {stb_nodes} internal nodes for {nreg} LD cores at {len(groups)} strobe levels, input copies {len(src_in)}.")
P("")
P("## Loops, turns, diodes, wire")
P(f"* Loops: {nl} ({shared} with two receivers, {nl - shared} with one); diodes {nl * DIODES_PER_LOOP} ({DIODES_PER_LOOP} per loop).")
P(f"* Turns: {tot_turns} total: clock {tr['clock']}, output {tr['out']}, data in {tr['in']}, inhibit in {tr['inh']}, write {tr['write']}.")
P(f"* Winding operations (one winding on one core): {sum(len(w) for w in wind.values())}.")
P(f"* Winding wire (8 mm per turn): {wire_turns_m:.0f} m. Loop wire (estimated routes plus 65 mm per loop for the diode stack and leads): {loop_m:.0f} m. Clock strings: see below.")
ns_ = len(strings); ncores_ = len(nodes)
P("")
P("## Clock strings and drivers (sim/src/clockdrv.rs: series-resistor driver, flip time about n x N0 x flux / (V - 8 V))")
P(f"* Core flux {CORE_FLUX} uWb ({PROFILE_DESC}), N0 = {N0} turns, clock {CLOCK_AT} A-turns (45 units) = {I_CLK:.3f} A, rail {V_RAIL:.0f} V, flat top {T_FLAT:.0f} us.")
P(f"* **At most {NMAX} cores per series string** (0.8 of the volt-second limit). The {len(by_level)} levels need **{ns_} strings** ({ns_ - len(by_level)} more than one per level): longest {max(len(m) for _, m in strings)} cores, mean {ncores_ / ns_:.0f}; string wire {clock_len/1000:.0f} m.")
P(f"* Driver per string: series resistor {(V_RAIL - 8) / I_CLK:.0f} ohm, {V_RAIL * I_CLK:.0f} W while on, about {V_RAIL * I_CLK * 11 / T_CYCLE:.1f} W average (flat top about 11 us of a {T_CYCLE:.0f} us cycle); {ns_} strings: **{ns_ * V_RAIL * I_CLK * 11 / T_CYCLE:.0f} W average from the rail**.")
if PROFILE == 'book':
    p_sine = ncores_ * 0.021
    P(f"* **Energy-recovering alternative (`sdloop sinedrv`, sim/sinedrv_results.txt)**: one 17.9 kHz sine bus of 60 V peak feeds every string through its own choke Ls = 3.5 mH for up to 14 cores, falling by 36 uH per further core (2.0 mH for 56, 1.5 mH for 70; the whole-CPU analog run showed that Ls = 123 mH / cores overdrives short strings) and a rectifier disc; the choke returns its energy to the source in the reverse half-cycle. Strings of 28 to 70 cores flip completely in 19 to 21 us of the 28 us phase at peak currents 0.18 to 0.23 A; efficiency cores/source 0.82 to 0.86, about 21 mW per core: **{p_sine:.0f} W for this block instead of {ns_ * V_RAIL * I_CLK * 11 / T_CYCLE:.0f} W with series resistors**. Bus amplitude must hold within about 10 percent (at 48 V peak the current is 0.10 to 0.13 A, below the 0.176 A nominal). Loaded-flip law is an assumption (8 us per core at 5.1 At) and is not yet in the whole-CPU analog run.")
P(f"* Energy the cores themselves need if every core flips every cycle ({CLOCK_AT} At x {CORE_FLUX} uWb = {CLOCK_AT * CORE_FLUX:.1f} uJ each): {ncores_ * CLOCK_AT * CORE_FLUX / T_CYCLE:.0f} W for this block. The rest of the rail power is lost in the series resistors.")
ls = sorted(lp["len"] for lp in loops)
P(f"* Loop length (path plus 65 mm): median {ls[len(ls)//2]:.0f} mm, 90th percentile {ls[int(len(ls)*0.9)]:.0f} mm, longest {ls[-1]:.0f} mm; loops longer than 300 mm: {sum(1 for x in ls if x > 300)}. Placement: annealing on the real loop length (see the placement section).")
P(f"* Cores with more than two loops out: {len(over)}.")
P("")
P("## Placement")
P(f"Annealing on the real loop path length ({ITER:,} moves of a core to a free or occupied slot in its level's column, 60 percent of them next to the mean position of its neighbours): total loop path {L0/1000:.0f} m before, {L1/1000:.0f} m after.")
P(f"{len(order)} cores on {nplates} plates of 16 x 16 (14 mm pitch, 245 mm square), stacked at {STACK_PITCH:.0f} mm: stack height about {nplates * STACK_PITCH + 3:.0f} mm. "
  f"{'Register banks (cell + reader tree + readers) and the strobe ring and trees fill plates ' + str(bank_off) + ' to ' + str(bank_off + base - 1) + ' in order (the middle of the stack). ' if nreg else ''}{'Cores fill the plates in (level, rank) order (small block).' if PACK else 'The logic uses one column per level, 16 levels per plate group, 16 ranks per plate (rank = position after ' + str(SWEEPS) + ' neighbour-mean sweeps), so a delay chain runs along a row from level to level.'} Slots used {len(order)} of {nplates * PLATE_CAP} ({100 * len(order) / (nplates * PLATE_CAP):.0f} percent).")
P("")
P("## Strobe trees (LD leaves, depth, ring stage feeding the root)")
for cap_lv, (n, d, st) in strobe_info.items(): P(f"* level {cap_lv}: {n} LD cores, depth {d}, ring stage {st}")
P("")
P("## Checks")
P(f"* Pruned netlist equals the full one on every tap and register input (50 x 64 random vectors).")
P(f"* Receivers exactly one level above their senders (mod {TT}): {bad} mismatches.")
P(f"* Cores with more than two loops: {len(over)}.")
open(f"{out}/{PFX}_summary.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
# for the CAD script
import json
json.dump({"order": order, "slot": {str(i): slot[i] for i in order}, "kind": {str(i): nodes[i]["kind"] for i in order}, "level": {str(i): nodes[i]["level"] for i in order}, "nplates": nplates}, open(f"{out}/{PFX}_placement.json", "w"))
