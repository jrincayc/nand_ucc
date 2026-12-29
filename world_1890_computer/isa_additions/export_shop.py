"""Package the shop workload (workloads/shop) as SHOP for netlist_sim; checks the arm log against expected.txt.
Usage (from isa/): NL_AW=14 PYTHONPATH=..:. python3 ../world_1890_computer/isa_additions/export_k5.py WORKDIR OUTDIR
Runs the reference CPU model and the gate netlist side by side, checks the arm log against expected.txt, writes OUTDIR/K5.prog.txt."""
import sys, os
import nl_hackvn_fast, nl_hackvn_flags, nandgen
import isahack_flags as H, common
from fastsim import Fast
nl_hackvn_fast.nl_hackvn.incrementer = nl_hackvn_fast.incrementer_fast
nl_hackvn_flags.incrementer = nl_hackvn_fast.incrementer_fast
nandgen.adder_c = nl_hackvn_fast.adder_c_fast
work, out = sys.argv[1], sys.argv[2]
name = sys.argv[3] if len(sys.argv) > 3 else 'K5'
rom = open(f'{work}/rom.bin', 'rb').read()
exp = list(map(int, open(f'{work}/expected.txt').read().split()))
c = nl_hackvn_flags.build_hackvn_flags(2)
Fast.boundary = lambda self: self.st('st') & 1
m = common.Machine(); m.load_rom(0, rom)
ram0, rom0 = bytes(m.ram), bytes(m.rom)
mr = common.Machine(); mr.load_rom(0, rom); ref = H.CPU(mr)
fs = Fast(c, 'addr')
fs.setbus('reset', 1); fs.setbus('rdata', 0); fs.evaluate(); fs.tick(); fs.setbus('reset', 0)
ticks = instrs = 0
while True:
    alive = ref.step(); instrs += 1
    while True:
        a = fs.addr(); fs.setbus('rdata', m.peek(a)); fs.evaluate()
        if fs.out('we'): m.wr(a, fs.out('wdata'))
        fs.tick(); ticks += 1
        if fs.boundary(): break
    if not alive: break
    if instrs > 5_000_000: sys.exit('no halt')
dec = m.armlog
assert m.armlog == mr.armlog, 'netlist and reference model differ'
n = len(dec)
exp = exp
got=[f"{r} {v}" for r,v in dec]; want=[" ".join(map(str,exp[i:i+2])) for i in range(0,len(exp),2)]
if got!=want:
    k=next((i for i,(x,y) in enumerate(zip(got,want)) if x!=y),min(len(got),len(want))); print("first diff at",k,got[:8],want[:8],len(got),len(want)); sys.exit(1)
print(name, 'ticks', ticks, 'instrs', instrs, 'ram bytes used', max(i for i, b in enumerate(m.ram) if b) + 1)
with open(f'{out}/{name}.prog.txt', 'w') as f:
    f.write(f'ram {ram0.hex()}\nrom {rom0.hex()}\nticks {ticks}\ninstrs {instrs}\nfram {bytes(m.ram).hex()}\n')
    f.write(f'arm {len(m.armlog)}\n' + ''.join(f'{r} {v}\n' for r, v in m.armlog))
