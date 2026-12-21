import random, sys
import nl_acc8, nl_acc8_fast
nl_acc8.build_acc8 = nl_acc8_fast.build_acc8_prefix
import fuzz_acc8, lockstep
tot = 0
for seed in range(30):
    img = fuzz_acc8.gen(random.Random(seed), 600)
    i, t = lockstep.run_image(fuzz_acc8.I, fuzz_acc8.c, fuzz_acc8.ref_state, fuzz_acc8.net_state, img, seed)
    tot += i
print('fuzz ok, instructions compared:', tot, 'NAND', len(fuzz_acc8.c.gates))
