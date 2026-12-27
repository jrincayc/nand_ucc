"""Memory select and output logic for the 14-bit machine (MEMORY_MAP.md, ROM.md R5), as NAND netlists for netlist_sim `comb`.
  memsel: inputs a[14], we.  Outputs: romrow[256] (power-driver enables, group x row), romcol[16], ramword[256], ramwe, armstrobe[16].
  memout: inputs s0[256] (16 groups x 16 bits, group-major), a0, ramd[8].  Output rdata[8].
Usage (from isa/): PYTHONPATH=..:. python3 ../world_1890_computer/isa_additions/gen_memsel.py OUTDIR"""
import sys, os
from nandgen import *

def onehot4(n, bits, base=ONE):
    return onehot(n, bits, base)

def build_memsel():
    n = Net(2)
    a = n.bus_in('a', 14)
    we = n.bus_in('we', 1)[0]
    romsel = n.xor(a[13], a[12])                        # 0x1000-0x2FFF
    # coincident select: 64 row lines x 64 column lines (each a 3x3-bit predecode AND). The Cu2O select disc at each
    # word core is the second AND, so no 256 group-row products are formed. Sense grouping (255 cores per sense wire)
    # is a wiring choice independent of this. rows: a1..a6 (gated by romsel), cols: a7,a8,a9,a10,a11,a13.
    r_lo, r_hi = onehot(n, a[1:4], romsel), onehot(n, a[4:7])
    c_lo, c_hi = onehot(n, a[7:10]), onehot(n, [a[10], a[11], a[13]])
    romrow = [n.and_(r_hi[i], r_lo[j]) for i in range(8) for j in range(8)]
    romcol = [n.and_(c_hi[i], c_lo[j]) for i in range(8) for j in range(8)]
    lo = onehot4(n, a[0:4])
    hi_all = onehot4(n, a[4:8])
    hz = n.not_(or_tree(n, a[8:14]))                    # a13..a8 all zero: RAM region
    # RAM select cores (RAM_LSM.md) sit in a 16 x 16 diode matrix like the ROM: 16 row lines (gated by the RAM region) and
    # 16 column lines; the Cu2O disc in series with each select core's drive winding is the AND. No 256 word-line products.
    ramrow = [n.and_(hz, h) for h in hi_all]
    # anticoincidence select (RAM_LSM.md): every column except the selected one is driven during the read,
    # so the column line is (RAM region) AND NOT (column selected): one inhibit core each
    ramcol = [n.and_(hz, n.not_(l)) for l in lo]
    ramwe = n.and_(hz, we)
    # a13..a12 = 00 and a11..a4 = 1: AND tree, balanced
    t = [n.not_(a[13]), n.not_(a[12])] + list(a[4:12])
    while len(t) > 1:
        t = [n.and_(t[i], t[i + 1]) if i + 1 < len(t) else t[i] for i in range(0, len(t), 2)]
    armsel = n.and_(we, t[0])
    armstrobe = [n.and_(armsel, l) for l in lo]
    return n.finalize({'romrow': romrow, 'romcol': romcol, 'ramrow': ramrow, 'ramcol': ramcol, 'ramwe': [ramwe], 'armstrobe': armstrobe})

def build_memout():
    n = Net(2)
    s0 = n.bus_in('s0', 256)
    a0 = n.input('a0')
    ramd = n.bus_in('ramd', 8)
    word = []
    for k in range(16):
        word.append(or_tree(n, [s0[g * 16 + k] for g in range(16)]))
    na0 = n.not_(a0)
    rd = []
    for k in range(8):
        romb = n.or_(n.and_(na0, word[k]), n.and_(a0, word[8 + k]))
        rd.append(n.or_(romb, ramd[k]))
    return n.finalize({'rdata': rd})

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, c in (('memsel', build_memsel()), ('memout', build_memout())):
        open(f'{out}/{name}.netlist.txt', 'w').write(c.to_text())
        with open(f'{out}/{name}.iface.txt', 'w') as f:
            for k, v in c.buses.items(): f.write(f'bus {k} ' + ' '.join(map(str, v)) + '\n')
            for k, v in c.outs.items(): f.write(f'out {k} ' + ' '.join(map(str, v)) + '\n')
        print(name, 'NAND gates', len(c.gates), 'inputs', c.n_in)
