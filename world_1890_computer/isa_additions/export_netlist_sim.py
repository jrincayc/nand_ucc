"""Export the registered-flags Hack-vN for world_1890_computer/netlist_sim: interface file and program packages with
reference results (tick count, final RAM, ARM log) from the Python netlist run. Usage: PYTHONPATH=..:. python3 export_netlist_sim.py OUTDIR"""
import sys, os, random
import nl_hackvn_fast, nl_hackvn_flags, nandgen
import isahack_flags as H, common
from fastsim import Fast
nl_hackvn_fast.nl_hackvn.incrementer = nl_hackvn_fast.incrementer_fast
nl_hackvn_flags.incrementer = nl_hackvn_fast.incrementer_fast
nandgen.adder_c = nl_hackvn_fast.adder_c_fast
c = nl_hackvn_flags.build_hackvn_flags(2)
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
open(f'{out}/hackvn_flags.netlist.txt', 'w').write(c.to_text())
with open(f'{out}/hackvn_flags.iface.txt', 'w') as f:
    for k, v in c.buses.items(): f.write(f'bus {k} ' + ' '.join(map(str, v)) + '\n')
    for k, v in c.outs.items(): f.write(f'out {k} ' + ' '.join(map(str, v)) + '\n')
Fast.boundary = lambda self: self.st('st') & 1
for k in common.KERNELS:
    code = H.assemble(k, common.P)
    m = common.Machine(); m.load_rom(0, code)
    common.prepare(k, m, random.Random(f'1-{k}'))
    ram0, rom0 = bytes(m.ram), bytes(m.rom)
    fs = Fast(c, 'addr')
    fs.setbus('reset', 1); fs.setbus('rdata', 0); fs.evaluate(); fs.tick(); fs.setbus('reset', 0)
    ref = H.CPU(common.Machine()); # only used to know when the program halts
    mr = common.Machine(); mr.load_rom(0, code); common.prepare(k, mr, random.Random(f'1-{k}'))
    ref = H.CPU(mr)
    ticks = instrs = 0
    while True:
        alive = ref.step(); instrs += 1
        while True:
            a = fs.addr(); fs.setbus('rdata', m.peek(a)); fs.evaluate()
            if fs.out('we'): m.wr(a, fs.out('wdata'))
            fs.tick(); ticks += 1
            if fs.boundary(): break
        if not alive: break
    with open(f'{out}/{k}.prog.txt', 'w') as f:
        f.write(f'ram {ram0.hex()}\nrom {rom0.hex()}\nticks {ticks}\ninstrs {instrs}\nfram {bytes(m.ram).hex()}\n')
        f.write(f'arm {len(m.armlog)}\n' + ''.join(f'{r} {v}\n' for r, v in m.armlog))
    print(k, 'ticks', ticks, 'instrs', instrs, 'arm', len(m.armlog))
