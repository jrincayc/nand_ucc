"""Count the register cells, reader trees and strobe trees around the MDR CPU netlist (see run_cells.sh and STROBE_GATE.md).
Per stored cell (rung 1 cell, validated in sim 'rung1'): O, R, Q = 3 cores + 1 LD core (leaf of the strobe tree).
Reader tree: Q drives O and one root reader; c readers need c-1 internal cores; leaves arrive at level 1 + ceil(log2 c).
Strobe tree: leaves = LD cores of the registers written at that level; internals = sum ceil(n/2^k), k>=1, minus the root (the gate core)."""
import math, subprocess, os, sys
mem = sys.argv[1] if len(sys.argv) > 1 else '17'
B = sys.argv[2] if len(sys.argv) > 2 else 'data/hackvn_mdr_gate'
def run(env, T=None):
    e = dict(os.environ, **env)
    out = subprocess.run(['./target/release/netlist_sim', 'run', B + '.netlist.txt', B + '.iface.txt', 'data/K3.prog.txt', 'k=4', 'w=8', f'mem={mem}'], env=e, capture_output=True, text=True).stdout
    cores = int(out.split('physical netlist: ')[1].split(' cores')[0]); t = int(out.split('T = ')[1].split(' ')[0])
    return cores, t, out
c0, t0, _ = run({'NS_COPIES_OUT': '/tmp/copies.txt', 'NS_CELL': '2', 'NS_STROBE_T': '28'})
rows = [tuple(int(x) for x in l.split()) for l in open('/tmp/copies.txt')]
print(f'baseline (cell write latency 2, sources at level 0): {c0} cores, T {t0}')
def tree_internal(n):
    tot, k = 0, 1
    while n > 1:
        n = math.ceil(n / 2); tot += n; k += 1
    return max(tot - 1, 0)       # minus the root, which is the gate core
for cap in (1, 2, 4, 99):
    lv = []; cells = 0; reader_int = 0
    for c, cl in rows:
        per = min(c, cap); n = math.ceil(c / per); cells += n
        reader_int += n * (per - 1)
        lv.append(1 + (math.ceil(math.log2(per)) if per > 1 else 0))
    open('/tmp/srclvl_c.txt', 'w').write('\n'.join(map(str, lv)))
    best = None
    for T in ((28, 30, 32, 34) if 'gate' in B else (0,)):
        cores, t, out = run({'NS_SRCLVL_FILE': '/tmp/srclvl_c.txt', 'NS_CELL': '2', 'NS_STROBE_T': str(T)})
        if best is None or t - 2 == T: best = (cores, t, T)
        if t - 2 == T: break
    cores, t, _ = best
    levels = {}
    for (c, cl), l in zip(rows, lv): levels.setdefault(cl, 0); levels[cl] += math.ceil(c / min(c, cap))
    strobe = sum(tree_internal(n) for n in levels.values())
    extra = cells * 4 + reader_int + strobe + 26
    print(f'readers per cell <= {cap}: sources at level 1..{max(lv)}; netlist {cores} cores, T {t}; cells {cells} (x4 = {cells*4}), reader-tree internals {reader_int}, strobe-tree internals {strobe}, ring 26; total {cores + extra} cores at T {t}')
