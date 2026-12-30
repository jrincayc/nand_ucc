"""Run the tapecopy workload on the reference CPU and the gate netlist with the tape device model.
Usage (from isa/): NL_AW=14 PYTHONPATH=..:. python3 ../world_1890_computer/isa_additions/export_tape.py WORKDIR [NROWS] [TICK_MS] [FEED_MS] [STRIKE_MS]"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nl_hackvn_fast, nl_hackvn_flags, nandgen
import isahack_flags as H, common
from fastsim import Fast
from tape_device import TapeDev
nl_hackvn_fast.nl_hackvn.incrementer = nl_hackvn_fast.incrementer_fast
nl_hackvn_flags.incrementer = nl_hackvn_fast.incrementer_fast
nandgen.adder_c = nl_hackvn_fast.adder_c_fast
work = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 200; tick_ms = float(sys.argv[3]) if len(sys.argv) > 3 else 1.4
rom = open(f'{work}/rom.bin', 'rb').read()
rng = random.Random(7); src = [rng.randrange(256) for _ in range(n)]
class M(common.Machine):
    def __init__(self, dev): super().__init__(); self.dev = dev
    def peek(self, a):
        a &= common.AMASK
        return self.dev.read(a) if a in (0x0FE0, 0x0FE1) else super().peek(a)
    def wr(self, a, v):
        a &= common.AMASK
        if a in (0x0FE0, 0x0FE1): self.dwrite += 1; self.dev.write(a, v & 255)
        else: super().wr(a, v)
c = nl_hackvn_flags.build_hackvn_flags(2)
Fast.boundary = lambda self: self.st('st') & 1
FEED = float(sys.argv[4]) if len(sys.argv) > 4 else 40; STRIKE = float(sys.argv[5]) if len(sys.argv) > 5 else 30
dev_n = TapeDev(src, tick_ms, feed_ms=FEED, strike_ms=STRIKE); m = M(dev_n); m.load_rom(0, rom); ram0, rom0 = bytes(m.ram), bytes(m.rom)
fs = Fast(c, 'addr')
fs.setbus('reset', 1); fs.setbus('rdata', 0); fs.evaluate(); fs.tick(); fs.setbus('reset', 0)
ticks = instrs = 0; last = None; tlast = 0; stamps = []
while True:
    instrs += 1
    while True:
        a = fs.addr(); fs.setbus('rdata', m.peek(a)); fs.evaluate()
        if fs.out('we'): m.wr(a, fs.out('wdata'))
        fs.tick(); dev_n.tick(); ticks += 1
        if fs.boundary(): break
        if len(dev_n.dst) > len(stamps): stamps.append((ticks, instrs))
    st = (dev_n.spos, len(dev_n.dst))
    if st != last: last = st; tlast = ticks
    if ticks - tlast > 600 and dev_n.spos >= n: break
    if instrs > 5_000_000: sys.exit('no halt')
ticks -= 600; instrs = instrs  # idle tail after the last row
print('rows', n, 'ticks', ticks, 'instrs (incl. tail)', instrs, 'ticks/row %.1f' % (ticks / n), 'instr/row %.1f' % (instrs / n), 'ms/row at %.2f ms/tick: %.0f' % (tick_ms, ticks / n * tick_ms))
dt = [b[0] - a[0] for a, b in zip(stamps, stamps[1:])]; di = [b[1] - a[1] for a, b in zip(stamps, stamps[1:])]
print('per row (strike to strike): %.1f ticks, %.1f instructions, %.0f ms at %.2f ms/tick' % (sum(dt) / len(dt), sum(di) / len(di), sum(dt) / len(dt) * tick_ms, tick_ms))
print('punched equals source:', dev_n.dst == src, 'protocol errors:', dev_n.errors[:3], len(dev_n.errors))
if os.environ.get('TAPE_PROG'):      # package for netlist_sim (NS_TAPE port model): TAPE_PROG=out/TC.prog.txt
    with open(os.environ['TAPE_PROG'], 'w') as f:
        f.write(f'ram {ram0.hex()}\nrom {rom0.hex()}\nticks {ticks}\ninstrs {instrs}\nfram {bytes(m.ram).hex()}\narm 0\n')
        f.write(f'tickms {tick_ms}\nfeedms {FEED}\nstrikems {STRIKE}\ntapesrc {bytes(src).hex()}\ntapedst {bytes(dev_n.dst).hex()}\n')

sys.exit(0 if dev_n.dst == src and not dev_n.errors else 1)
