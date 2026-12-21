import sys
import nl_acc8_fast
c = nl_acc8_fast.build_acc8_prefix(2)
print('NAND', len(c.gates), 'DFF', c.n_dff)
if len(sys.argv) > 1 and sys.argv[1] == 'write':
    open('acc8_fast.netlist.txt', 'w').write(c.to_text())
else:
    import isaacc, common, lockstep
    from fastsim import Fast
    Fast.boundary = lambda self: self.st('st') & 1
    rs = lambda r: (r.pc, r.acc, r.p, r.z, r.c)
    ns = lambda f: (f.st('pc'), f.st('acc'), f.st('p'), f.st('z'), f.st('c'))
    for k in common.KERNELS:
        print(k, lockstep.run_lockstep(isaacc, c, rs, ns, k)['ok'])
