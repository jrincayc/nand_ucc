import sys
import nl_hackvn, nl_hackvn_fast
mode = sys.argv.pop(1)
nl_hackvn.build_hackvn = lambda level=2: nl_hackvn_fast.build(mode, level)
import fuzz_hack
import random, lockstep
import isahack as H
tot = 0
for seed in range(30):
    img = fuzz_hack.gen(random.Random(seed), 800)
    i, t = lockstep.run_image(H, fuzz_hack.c, fuzz_hack.ref_state, fuzz_hack.net_state, img, seed)
    tot += i
print('fuzz ok (mode %s), instructions compared:' % mode, tot, 'NAND', len(fuzz_hack.c.gates))
