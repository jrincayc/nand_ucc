"""Demo rungs 1-4 as NAND/DFF netlists for the native mapper (sdloop chain native).
Usage (from isa/): PYTHONPATH=..:. python3 ../world_1890_computer/demo/gen_demo.py OUTDIR"""
import sys, os
from nandgen import *

def rung1():                      # one register bit: q <= load ? d : q
    n = Net(1); d = n.bus_in('d', 1)[0]; ld = n.bus_in('ld', 1)[0]
    q = n.dff_bus(1); register(n, q, ld, [d])
    return n.finalize({'q': q})

def rung2():                      # half adder
    n = Net(1); a = n.bus_in('a', 1)[0]; b = n.bus_in('b', 1)[0]
    s, c = n.half_adder(a, b)
    return n.finalize({'s': [s], 'c': [c]})

def rung3():                      # half adder + full adder
    n = Net(1); a = n.bus_in('a', 2); b = n.bus_in('b', 2)
    s0, c0 = n.half_adder(a[0], b[0]); s1, c1 = n.full_adder(a[1], b[1], c0)
    return n.finalize({'s': [s0, s1], 'c': [c1]})

def rung4(sequencer=True):        # A, B, S registers (2 bits), carry flag, 3-state sequencer, 2-word diode ROM
    n = Net(1)
    sel = n.bus_in('sel', 1)[0]; rst = n.bus_in('rst', 1)[0]
    st = n.dff_bus(2)             # 00 load A,B   01 S<=A+B   1x hold
    n.set_d(st[0], n.and_(n.not_(rst), n.and_(n.not_(st[0]), n.not_(st[1]))))
    n.set_d(st[1], n.and_(n.not_(rst), n.or_(st[0], st[1])))
    ld = n.and_(n.not_(st[0]), n.not_(st[1])); lds = st[0]
    # ROM rows (word lines): row0 = ld & ~sel : A=01 B=01 (1+1);  row1 = ld & sel : A=01 B=10 (1+2)
    r0 = n.and_(ld, n.not_(sel)); r1 = n.and_(ld, sel)
    rom = {'a0': n.or_(r0, r1), 'a1': ZERO, 'b0': r0, 'b1': r1}   # diodes: a0 has 2, b0 1, b1 1
    A = n.dff_bus(2); B = n.dff_bus(2); S = n.dff_bus(2); C = n.dff_bus(1)
    register(n, A, ld, [rom['a0'], rom['a1']]); register(n, B, ld, [rom['b0'], rom['b1']])
    s0, c0 = n.half_adder(A[0], B[0]); s1, c1 = n.full_adder(A[1], B[1], c0)
    register(n, S, lds, [s0, s1]); register(n, C, lds, [c1])
    return n.finalize({'A': A, 'B': B, 'S': S, 'C': C, 'st': st})

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, f in [('rung1', rung1), ('rung2', rung2), ('rung3', rung3), ('rung4', rung4)]:
        c = f(); open(f'{out}/{name}.netlist.txt', 'w').write(c.to_text())
        print(name, 'NAND', len(c.gates), 'DFF', c.n_dff)
