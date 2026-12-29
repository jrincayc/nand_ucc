"""Add a memory data register (MDR) and a register hold to the Hack-vN flags netlist.
Reads data/hackvn_flags.{netlist,iface}.txt, writes data/hackvn_mdr.{netlist,iface}.txt.
  wait_now = p and not w       p = st1 | st2 | st8 | st16 | (st4 & ir12)   (state alone, see MEMORY_LATENCY.md)
  hold     = wait_now and not reset
  every old register: D' = hold ? q : D        MDR (8 DFFs): D = hold ? rdata : mdr      w (1 DFF): D = hold
  write enable: we' = we and not hold          CPU reads the MDR, not the rdata inputs
HOLD=0 leaves the registers unheld (the held-by-gated-strobe variant): then only the MDR, w and we gating are added."""
import sys, os
HOLD = os.environ.get('HOLD', '1') != '0'
GATE = os.environ.get('GATE', '0') == '1'   # HOLD=0 and GATE=1: strobe gate cores W16 = sa & not hold, W26 = sb & not hold
NIN0, NDFF = 9, 57
NIN = NIN0 + (2 if GATE else 0)
lines = open('data/hackvn_flags.netlist.txt').read().split('\n')
dffd, gates = [], []
for l in lines:
    t = l.split()
    if len(t) == 3 and t[1] == '<=': dffd.append(int(t[2][1:]))
    elif len(t) == 5 and t[2] == 'NAND': gates.append((int(t[0][1:]), int(t[3][1:]), int(t[4][1:])))
assert len(dffd) == NDFF
NEWD = 9
MDR0, WFL = NIN + NDFF, NIN + NDFF + 8           # MDR output wires, then the w flag
SH = NIN - NIN0                                  # inserted strobe inputs shift every register wire
def rm(x):                                       # old wire -> new wire
    if x < 8: return MDR0 + x                    # rdata -> MDR output
    if x < NIN0: return x
    if x < NIN0 + NDFF: return x + SH
    return x + NEWD + SH
out = [(g + NEWD + SH, rm(a), rm(b)) for g, a, b in gates]
nxt = [max(g for g, _, _ in out) + 1]
def nand(a, b):
    g = nxt[0]; nxt[0] += 1; out.append((g, a, b)); return g
def not_(a): return nand(a, a)
def and_(a, b): return not_(nand(a, b))
def or_(a, b): return nand(not_(a), not_(b))
st1, st2, st4, st8, st16, ir12 = [x + SH for x in (58, 59, 60, 61, 62, 57)]
p = or_(or_(st1, st2), or_(or_(st8, st16), and_(st4, ir12)))
wait_now = and_(p, not_(WFL))
nreset = not_(8)
hold = and_(wait_now, nreset)
nhold = not_(hold)
def mux(sel, nsel, a_when_sel, b_else):
    return nand(nand(a_when_sel, sel), nand(b_else, nsel))
newd = []
for i, d in enumerate(dffd):
    dn = rm(d)
    newd.append(mux(hold, nhold, NIN + i, dn) if HOLD else dn)
for k in range(8):
    newd.append(mux(hold, nhold, k, MDR0 + k))   # load rdata input k when holding
newd.append(hold)
# write enable gate
iface = open('data/hackvn_flags.iface.txt').read().split('\n')
res = []
for l in iface:
    t = l.split()
    if not t: continue
    if t[0] == 'bus' and t[1] == 'reset': res.append(l)
    elif t[0] == 'out' and t[1] == 'we':
        we_new = and_(rm(int(t[2])), nhold)
        res.append(f'out we {we_new}')
    elif t[0] == 'out':
        res.append(' '.join(t[:2] + [str(rm(int(x))) for x in t[2:]]))
    else:
        res.append(l)
res.append(f'out hold {hold}')
if GATE:
    res.append('bus strobe 9 10')
    res.append(f'out wstrobe {and_(9, nhold)} {and_(10, nhold)}')
open('data/hackvn_mdr.iface.txt', 'w').write('\n'.join(res) + '\n')
txt = [f'in {NIN}', f'dff {NDFF + 9}']
txt += [f'q{i} <= w{d}' for i, d in enumerate(newd)]
txt += [f'w{g} = NAND w{a} w{b}' for g, a, b in sorted(out)]
open('data/hackvn_mdr.netlist.txt', 'w').write('\n'.join(txt) + '\n')
print('gates', len(out), 'old', len(gates), 'new wires up to', nxt[0] - 1)
