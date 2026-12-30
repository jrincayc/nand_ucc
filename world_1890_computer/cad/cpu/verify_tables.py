"""Rebuilds the logic from out/cpu_loops.csv and out/cpu_cores.csv only (names, senders, receivers, inhibit marks) and compares every tap and register
input with the netlist_sim dump on random vectors: checks that the exported wire list carries the same function as the physical netlist.
Usage: [PFX=memsel|memout] python3 verify_tables.py [phys_dump]"""
import csv, sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(HERE, "out")
PFX = os.environ.get("PFX", "cpu")
dump = sys.argv[1] if len(sys.argv) > 1 else "/tmp/cpu_phys.txt"
M = 2**64 - 1
cores_csv = list(csv.DictReader(open(f"{out}/{PFX}_cores.csv")))
kind = {r["name"]: r["kind"] for r in cores_csv}
level = {r["name"]: int(r["level"]) for r in cores_csv}
pos, neg = {}, {}
for r in csv.DictReader(open(f"{out}/{PFX}_loops.csv")):
    for t in r["receivers"].split():
        if t.endswith("(-)"): neg.setdefault(t[:-3], []).append(r["sender"])
        elif t in kind: pos.setdefault(t, []).append(r["sender"])
# original netlist
cores, cap, taps = {}, {}, {}
for l in open(dump):
    p = l.split()
    if p[0] == "core": cores[int(p[1])] = dict(k=p[2], a=int(p[3]), b=int(p[4]))
    elif p[0] == "capture": cap[int(p[1])] = int(p[3])
    elif p[0] == "tap": taps[int(p[1])] = int(p[2])
logic = [n for n in kind if kind[n] in ("DLY", "OR", "INH", "NOT", "ONE")]
srcs = [n for n in kind if kind[n] in ("RDR", "INP")]
order = sorted(logic, key=lambda n: level[n])
random.seed(7)
ok = 0
for trial in range(50):
    sv = {n: random.getrandbits(64) for n in srcs}
    v = dict(sv)
    sys.setrecursionlimit(10000)
    def val(n):
        if n in v: return v[n]
        k = kind[n]
        if k == "ONE": r = M
        elif k == "DLY": r = val(pos[n][0])
        elif k == "OR": r = val(pos[n][0]) | val(pos[n][1])
        else: r = val(pos[n][0]) & ~val(neg[n][0]) & M
        v[n] = r
        return r
    for n in order: val(n)
    # reference from the dump, with the same source values
    ref = {}
    for i in cores:
        if cores[i]["k"] == "Src": ref[i] = random.getrandbits(64)
    for n in srcs: ref[int(n[3:] if n.startswith("SRC") else n[2:])] = v[n]
    for i in sorted(i for i in cores if cores[i]["k"] != "Src"):
        c = cores[i]
        if c["k"] == "Dly": ref[i] = ref[c["a"]]
        elif c["k"] == "Or": ref[i] = ref[c["a"]] | ref[c["b"]]
        elif c["k"] == "Inh": ref[i] = ref[c["a"]] & ~ref[c["b"]] & M
        elif c["k"] == "One": ref[i] = M
    for r in list(taps.values()) + list(cap.values()):
        assert ref[r] == v[f"L{r}"], r
    ok += 1
print(f"wire list reproduces {len(taps)} taps and {len(cap)} register inputs on {ok} x 64 random vectors")
