"""Hack-vN with parallel-prefix carries (for the native inhibit/OR mapping, world_1890_computer/NATIVE_CARRY.md).
Same behaviour as nl_hackvn.py; only the incrementer and the ALU adder are rebuilt as Sklansky prefix trees.
mode: 'ripple' (original), 'inc' (prefix incrementer only), 'alu' (prefix adder only), 'both'."""
import nl_hackvn
from nandgen import *
import nandgen


def prefix_and(n, bits):
    """All prefix ANDs of bits (Sklansky): out[i] = bits[0] & ... & bits[i]."""
    m = len(bits)
    out = list(bits)
    step = 1
    while step < m:
        for i in range(m):
            if (i // step) % 2 == 1:
                j = (i // step) * step - 1
                out[i] = n.and_(out[i], out[j])
        step *= 2
    return out


def incrementer_fast(n, x, cin=ONE):
    assert cin == ONE
    pre = prefix_and(n, x)
    s = [n.not_(x[0])]
    for i in range(1, len(x)):
        s.append(n.xor(x[i], pre[i - 1]))
    return s


def adder_c_fast(n, x, y, cin=ZERO):
    assert cin == ZERO
    m = len(x)
    g = [n.and_(a, b) for a, b in zip(x, y)]
    p = [n.xor(a, b) for a, b in zip(x, y)]
    G, P = list(g), list(p)
    step = 1
    while step < m:
        nG, nP = list(G), list(P)
        for i in range(m):
            if (i // step) % 2 == 1:
                j = (i // step) * step - 1
                nG[i] = n.or_(G[i], n.and_(P[i], G[j]))
                nP[i] = n.and_(P[i], P[j])
        G, P = nG, nP
        step *= 2
    s = [p[0]] + [n.xor(p[i], G[i - 1]) for i in range(1, m)]
    return s, G[m - 1]


def and_tree(n, bits):
    bits = list(bits)
    while len(bits) > 1:
        nxt = [n.and_(bits[i], bits[i + 1]) for i in range(0, len(bits) - 1, 2)]
        if len(bits) % 2:
            nxt.append(bits[-1])
        bits = nxt
    return bits[0]


def alu_c_fastzero(n, x, y, zx, nx, zy, ny, f, no, cin=ZERO):
    """Same ALU, but the zero flag is taken from the pre-'no' value in parallel with the final xor:
    zero(out) = no ? all-ones(fxy) : all-zero(fxy)."""
    zero = [ZERO] * len(x)
    x1 = nandgen.bus_mux(n, x, zero, zx)
    x2 = nandgen.bus_mux(n, x1, nandgen.bus_not(n, x1), nx)
    y1 = nandgen.bus_mux(n, y, zero, zy)
    y2 = nandgen.bus_mux(n, y1, nandgen.bus_not(n, y1), ny)
    sm, cout = nandgen.adder_c(n, x2, y2, cin)
    fxy = nandgen.bus_mux(n, nandgen.bus_and(n, x2, y2), sm, f)
    out = nandgen.bus_mux(n, fxy, nandgen.bus_not(n, fxy), no)
    allzero = n.not_(nandgen.or_tree(n, fxy))
    allone = and_tree(n, fxy)
    zr = n.mux(allzero, allone, no)
    return out, zr, out[-1], cout


def build_with(builder, mode, level=2):
    oi, oa, oz = nl_hackvn.incrementer, nandgen.adder_c, nandgen.alu_c
    if mode in ('zero', 'all'):
        nandgen.alu_c = alu_c_fastzero
        nl_hackvn.incrementer = incrementer_fast
        nandgen.adder_c = adder_c_fast
    if mode in ('inc', 'both'):
        nl_hackvn.incrementer = incrementer_fast
    if mode in ('alu', 'both'):
        nandgen.adder_c = adder_c_fast
    try:
        return builder(level)
    finally:
        nl_hackvn.incrementer, nandgen.adder_c, nandgen.alu_c = oi, oa, oz


ORIG = nl_hackvn.build_hackvn


def build(mode, level=2):
    return build_with(ORIG, mode, level)


if __name__ == '__main__':
    import sys
    for mode in ('ripple', 'inc', 'alu', 'both', 'zero'):
        c = build(mode)
        print(mode, 'NAND', len(c.gates), 'DFF', c.n_dff)
    if len(sys.argv) > 1:
        c = build(sys.argv[1])
        open(sys.argv[2], 'w').write(c.to_text())
