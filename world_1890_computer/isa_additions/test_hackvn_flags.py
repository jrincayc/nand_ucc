import sys, random
import nl_hackvn_fast, nl_hackvn_flags, nandgen
import isahack_flags as H, common, lockstep
from fastsim import Fast
nl_hackvn_fast.nl_hackvn.incrementer = nl_hackvn_fast.incrementer_fast
nl_hackvn_flags.incrementer = nl_hackvn_fast.incrementer_fast
nandgen.adder_c = nl_hackvn_fast.adder_c_fast
c = nl_hackvn_flags.build_hackvn_flags(2)
print('NAND', len(c.gates), 'DFF', c.n_dff)
if len(sys.argv) > 1 and sys.argv[1] == 'write':
    open('hackvn_flags.netlist.txt', 'w').write(c.to_text()); sys.exit()
Fast.boundary = lambda self: self.st('st') & 1
rs = lambda r: (r.pc, r.A, r.D)
ns = lambda f: (f.st('pc'), f.st('a'), f.st('d'))
for k in common.KERNELS:
    r = lockstep.run_lockstep(H, c, rs, ns, k); print(k, r['ok'], r['ticks'], r['accesses'])
import fuzz_hack
tot = 0
for seed in range(30):
    img = bytearray(fuzz_hack.gen(random.Random(seed), 800))
    for k in range(0, len(img), 2):          # new semantics: a jump with destination A is not allowed
        w = img[k] | img[k + 1] << 8
        if w >> 13 == 7 and w & 7: w &= ~(4 << 3); img[k], img[k + 1] = w & 255, w >> 8
    img = bytes(img)
    i, t = lockstep.run_image(H, c, rs, ns, img, seed); tot += i
print('fuzz ok', tot)
