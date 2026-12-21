import sys, time
import isahack, common, lockstep
import nl_hackvn_fast
from fastsim import Fast
mode = sys.argv[1]
c = nl_hackvn_fast.build(mode)
Fast.boundary = lambda self: self.st('st') & 1
ref_state = lambda r: (r.pc, r.A, r.D)
net_state = lambda f: (f.st('pc'), f.st('a'), f.st('d'))
for k in sys.argv[2:] or common.KERNELS:
    t = time.time()
    print(k, lockstep.run_lockstep(isahack, c, ref_state, net_state, k), f'{time.time()-t:.0f}s', flush=True)
