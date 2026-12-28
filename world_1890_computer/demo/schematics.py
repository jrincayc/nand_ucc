"""Schematics for demo rungs 0-2 (SVG) plus a behavioural check of the logic.
Core = circle; signal windings are horizontal wires through it, the clock winding is the vertical wire.
Usage: python3 schematics.py OUTDIR [N0 N1 N2 Ni]"""
import sys, itertools, html

N0, N1, N2, NI = (int(x) for x in sys.argv[2:6]) if len(sys.argv) > 5 else (10, 12, 2, 3)
ND = 5           # 1N4148 diodes in series in every loop (rung 1 register bit needs 5, see sim/rung1_silicon_scan.txt)
RT, RW, RP, LS = '2.7R', '22R', '47R', '70uH'
NW = 10          # write winding on an input core (not simulated: the gate simulation sets input cores directly)

# ----------------------------------------------------------------------------- netlists
# core: (kind, [data inputs], [inhibit inputs], depth).  kinds: IN (switch input core), ONE, INH, OR, DLY
def rung0():
    return {'IA': ('IN', [], [], 0), 'IB': ('IN', [], [], 0), 'IC': ('IN', [], [], 0),
            'G1': ('INH', ['IA'], ['IB'], 1), 'D1': ('DLY', ['IC'], [], 1),
            'G2': ('OR', ['G1', 'D1'], [], 2), 'Y': ('DLY', ['G2'], [], 3)}, ['Y']

def rung1():
    return {'LD': ('IN', [], [], 0), 'D': ('IN', [], [], 0),
            'O': ('OR', ['Q', 'LD'], [], 1), 'R': ('INH', ['LD'], ['D'], 1),     # R = ld and not d
            'Q': ('INH', ['O'], ['R'], 2)}, ['Q']

def rung2():
    return {'IA': ('IN', [], [], 0), 'IA2': ('IN', [], [], 0), 'IB': ('IN', [], [], 0), 'IB2': ('IN', [], [], 0), 'ONE': ('ONE', [], [], 0),
            'G1': ('INH', ['IA'], ['IB'], 1), 'G2': ('INH', ['IB'], ['IA2'], 1), 'DA': ('DLY', ['IA'], [], 1), 'NB': ('INH', ['ONE'], ['IB2'], 1),
            'S': ('OR', ['G1', 'G2'], [], 2), 'C': ('INH', ['DA'], ['NB'], 2)}, ['S', 'C']

def check():
    """Phase-level behaviour: a core of depth d updates at phases with parity d%2."""
    def run(net, ins, steps=12, init=None):
        v = {k: 0 for k in net}; v.update(init or {})
        for k, (kind, _, _, _) in net.items():
            if kind == 'ONE': v[k] = 1
        for t in range(steps):
            for k, (kind, di, inh, dep) in net.items():
                if kind in ('IN', 'ONE'):
                    if kind == 'IN' and t % 2 == dep % 2: v[k] = ins[k]
                    continue
            new = {}
            for k, (kind, di, inh, dep) in net.items():
                if kind in ('IN', 'ONE') or t % 2 != dep % 2: continue
                x = (any(v[a] for a in di)) and not any(v[b] for b in inh) if kind != 'OR' else any(v[a] for a in di)
                new[k] = int(x)
            v.update(new)
        return v
    n, _ = rung0()
    for a, b, c in itertools.product((0, 1), repeat=3):
        assert run(n, {'IA': a, 'IB': b, 'IC': c})['Y'] == int((a and not b) or c)
    n, _ = rung1()
    for q0, ld, d in itertools.product((0, 1), repeat=3):
        # a loaded or held bit: run two cycles, check the stored value
        got = run(n, {'LD': ld, 'D': d}, 16, {'Q': q0, 'O': q0})['Q']
        assert got == (d if ld else q0), (q0, ld, d, got)
    n, _ = rung2()
    for a, b in itertools.product((0, 1), repeat=2):
        v = run(n, {'IA': a, 'IA2': a, 'IB': b, 'IB2': b})
        assert (v['S'], v['C']) == (a ^ b, a & b), (a, b, v)
    print('logic check passed for rungs 0-2')

# ----------------------------------------------------------------------------- drawing
class Svg:
    def __init__(s, w, h): s.w, s.h, s.o = w, h, []
    def add(s, x): s.o.append(x)
    def line(s, pts, col='#222', w=1.6, dash=None):
        d = ' '.join(f'{x},{y}' for x, y in pts)
        s.add(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
    def text(s, x, y, t, size=11, anchor='middle', col='#222', bold=False):
        s.add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{col}" font-family="sans-serif"' + (' font-weight="bold"' if bold else '') + f'>{html.escape(str(t))}</text>')
    def diode(s, x, y, col='#222'):             # conducts to the right
        s.add(f'<polygon points="{x-7},{y-7} {x-7},{y+7} {x+7},{y}" fill="{col}"/><line x1="{x+7}" y1="{y-8}" x2="{x+7}" y2="{y+8}" stroke="{col}" stroke-width="2"/>')
    def diode3(s, x, y, col='#222'):
        s.diode(x, y, col); s.text(x, y + 17, f'x{ND}', 8, 'middle', col)
    def coil(s, x, y, lab, col):
        s.add(f'<path d="M{x-20},{y} q5,-10 10,0 q5,-10 10,0 q5,-10 10,0 q5,-10 10,0" fill="none" stroke="{col}" stroke-width="1.6"/>'); s.dot(x - 22, y, 2.5, col); s.text(x, y + 14, lab, 8, 'middle', col)
    def res(s, x, y, lab, col='#222'):
        s.add(f'<rect x="{x-12}" y="{y-5}" width="24" height="10" fill="#fff" stroke="{col}" stroke-width="1.4"/>'); s.text(x, y - 8, lab, 9)
    def dot(s, x, y, r=3, col='#222'): s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>')
    def switch(s, x, y, lab):
        s.add(f'<circle cx="{x-9}" cy="{y}" r="2.5" fill="#222"/><circle cx="{x+9}" cy="{y}" r="2.5" fill="#222"/><line x1="{x-9}" y1="{y}" x2="{x+8}" y2="{y-9}" stroke="#222" stroke-width="1.6"/>'); s.text(x, y + 16, lab, 9)
    def gnd(s, x, y): s.line([(x, y), (x, y + 6)]); s.line([(x - 8, y + 6), (x + 8, y + 6)]); s.line([(x - 5, y + 10), (x + 5, y + 10)]); s.line([(x - 2, y + 14), (x + 2, y + 14)])
    def out(s): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}"><rect width="100%" height="100%" fill="#fff"/>' + ''.join(s.o) + '</svg>'

COL = {'IN': '#e8f0ff', 'ONE': '#e8f0ff', 'INH': '#cfe3ff', 'OR': '#fff3b0', 'DLY': '#e4e4e4'}
LOOPC = ['#c0392b', '#1e8449', '#7d3c98', '#d35400', '#117a8b', '#7f6000', '#a93226', '#2e4053', '#6c3483', '#196f3d', '#b9770e', '#1f618d']
R = 30
ROWS = {'tap': -17, 'out': -6, 'in1': 6, 'in2': 17}

def draw(title, net, outs, pos, fname, notes, W, H):
    H = H + 130
    s = Svg(W, H)
    s.text(W / 2, 20, title, 15, bold=True)
    HA, HB = 44, 60                       # top clock buses
    LA, LB = H - 22, H - 36               # clock return buses
    ymin = min(p[1] for p in pos.values()) - R
    pass
    # write rail
    s.line([(14, 90), (14, H - 280)], '#080', 2.2); s.text(16, 84, '+9 V write supply (continuous)', 9, 'start', '#080')
    recv = {}
    for k, (kind, di, inh, dep) in net.items():
        for a in di: recv.setdefault(a, []).append((k, 'd'))
        for a in inh: recv.setdefault(a, []).append((k, 'i'))
    used = {k: 0 for k in net}
    nloop = len(recv)
    for idx, (src, rl) in enumerate(recv.items()):
        col = LOOPC[idx % len(LOOPC)]
        xs, ys = pos[src]
        y0 = ys + ROWS['out']
        A = (xs - R - 12, y0)
        pts = [A, (xs + R + 12, y0)]
        s.dot(A[0], A[1], 3, col)
        dx = xs + R + 88
        s.diode3(dx, y0, col)
        s.res(xs + R + 66, y0, 'Rt '+RT, col)
        s.coil(xs + R + 36, y0, 'Ls ' + LS, col)
        xch = xs + R + 106 + 7 * (idx % 5)
        pts += [(xch, y0)]
        last = (xch, y0)
        for (k, t) in rl:
            xr, yr = pos[k]
            used[k] += 1
            yy = yr + (ROWS['in1'] if used[k] == 1 else ROWS['in2'])
            xin = xr - R - 12
            if xr > xs:
                xm = xr - R - 22 - 5 * (idx % 4)
                pts += [(last[0], yy) if last[0] <= xm else (xm, last[1]), ]
                if last[0] > xm: pts += [(xm, last[1])]
                pts += [(xm, yy), (xin, yy)]
            else:                                   # feedback: go above
                yt = ymin - 18 - 9 * (idx % 4)
                xm = xr - R - 26 - 6 * (idx % 4)
                pts += [(last[0], yt), (xm, yt), (xm, yy), (xin, yy)]
            pts += [(xr + R + 12, yy)]
            last = (xr + R + 12, yy)
            polarity_dot = (xr + R + 12, yy) if t == 'i' else (xin, yy)
            s.dot(polarity_dot[0], polarity_dot[1], 3, col)
            s.text(xr - R - 2, yy - 3, f'{"Ni" if t == "i" else "N2"}={NI if t == "i" else N2}', 8, 'end', col)
        yret = H - 300 - 9 * (idx % 12)
        pts += [(last[0] + 8, last[1]), (last[0] + 8, yret), (A[0] - 6, yret), (A[0] - 6, A[1]), A]
        s.line(pts, col, 1.5)
        s.res(xs + R + 36 + 0, y0 - 0, '') if False else None
        s.text(xs - 2, y0 + 3 + 0, '', 8)
        s.text(xs + R + 14, y0 - 9, f'N1={N1}', 8, 'start', col)
        s.add(f'<rect x="{xs + R + 14 + 14}" y="{y0 - 3}" width="0" height="0"/>')
    for k, (kind, di, inh, dep) in net.items():
        x, y = pos[k]
        s.add(f'<circle cx="{x}" cy="{y}" r="{R}" fill="{COL[kind]}" fill-opacity="0.55" stroke="#222" stroke-width="2.2"/>')
        s.text(x, y + R + 14, k, 12, bold=True)
        s.text(x, y + R + 25, {'IN': 'input core', 'ONE': 'constant ONE', 'INH': 'inhibit', 'OR': 'OR', 'DLY': 'delay'}[kind] + f' L{dep}', 8.5, 'middle', '#555')
        ph = dep % 2 == 0
        cc = '#a00' if ph else '#06a'
        s.text(x, y - R - 6, f'clock string {"A" if ph else "B"}', 8, 'middle', cc)
        s.add(f'<circle cx="{x}" cy="{y}" r="{R-5}" fill="none" stroke="{cc}" stroke-width="1" stroke-dasharray="2,2"/>')
        if kind in ('IN', 'ONE'):
            yy = y + ROWS['in1']; xw = x - R - 12
            s.line([(14, yy), (xw - 40, yy)], '#080', 1.5); s.dot(14, yy, 3, '#080')
            s.res(xw - 28, yy, '', '#080'); s.text(xw - 20, yy + 15, 'Rw ' + RW, 8, 'middle', '#080')
            s.line([(xw - 16, yy), (x + R + 26, yy)], '#080', 1.5); s.dot(xw, yy, 3, '#080')
            s.text(x - R + 4, yy - 3, f'Nw={NW}', 8, 'end', '#080')
            # gated return: N-MOSFET with its body diode against the set-direction current
            qy = yy + 34
            s.line([(x + R + 26, yy), (x + R + 26, qy - 11)], '#080', 1.5)
            s.add(f'<rect x="{x+R+18}" y="{qy-11}" width="16" height="22" fill="#eaffea" stroke="#080" stroke-width="1.4"/>'); s.text(x + R + 26, qy + 3, 'Q', 9, 'middle', '#080')
            s.line([(x + R + 26, qy + 11), (x + R + 26, qy + 16)], '#080', 1.5); s.gnd(x + R + 26, qy + 16)
            s.line([(x + R + 34, qy), (x + R + 50, qy)], '#080', 1.2)
            if kind == 'IN':
                s.switch(x + R + 62, qy, 'SW-' + k if 'IA2' not in net else {'IA': 'SW-A', 'IA2': 'SW-A', 'IB': 'SW-B', 'IB2': 'SW-B'}[k])
                s.line([(x + R + 70, qy), (x + R + 84, qy)], '#080', 1.2)
                s.text(x + R + 86, qy + 3, 'WRG', 8, 'start', '#080')
            else:
                s.line([(x + R + 50, qy), (x + R + 84, qy)], '#080', 1.2); s.text(x + R + 86, qy + 3, 'WRG', 8, 'start', '#080')
    for k in outs:
        x, y = pos[k]
        yy = y + ROWS['tap']
        s.line([(x - R - 12, yy), (x + R + 30, yy)], '#333', 1.5); s.dot(x - R - 12, yy, 3, '#333')
        s.text(x + R + 4, yy - 3, f'N1={N1} tap', 8, 'start', '#333')
        s.diode3(x + R + 22, yy, '#333')
        s.line([(x + R + 30, yy), (x + R + 40, yy), (x + R + 40, yy - 6)], '#333'); s.line([(x + R + 40, yy - 6), (x + R + 40, yy - 12)], '#333')
        s.res(x + R + 40, yy - 20, 'Rp '+RP, '#333'); s.line([(x + R + 40, yy - 25), (x + R + 40, yy - 34)], '#333'); s.gnd(x + R + 40, yy - 34)
        s.line([(x - R - 12, yy), (x - R - 12, yy - 38), (x + R + 56, yy - 38), (x + R + 56, yy - 34)], '#333') if False else None
        s.text(x + R + 40, yy - 40, 'probe here', 8, 'middle', '#080')
    # clock strings: one series string per phase, same winding sense in every core
    for row, (ph, nm, cc) in enumerate([(0, 'A', '#a00'), (1, 'B', '#06a')]):
        cs = [k for k, v in net.items() if v[3] % 2 == ph]
        yy = H - 150 + 62 * row + 40
        s.text(10, yy - 18, f'clock string {nm}: drive pulse out, one series string, return (same winding sense in every core)', 9, 'start', cc)
        x = 40
        s.add(f'<rect x="8" y="{yy-8}" width="28" height="16" fill="#fff" stroke="{cc}"/>'); s.text(22, yy + 4, 'DRV ' + nm, 8, 'middle', cc)
        s.line([(36, yy), (x + 4, yy)], cc)
        for k in cs:
            s.coil(x + 24, yy, f'{k} N0={N0}', cc); s.line([(x + 4, yy), (x + 4, yy)], cc); s.line([(x + 44, yy), (x + 76, yy)], cc); x += 78
        s.line([(x - 22, yy), (x - 22, yy + 14), (22, yy + 14), (22, yy + 8)], cc)
    y = H - 6 - 12 * (len(notes) - 1) + 0
    for n in notes:
        s.text(10, y, n, 9.5, 'start', '#333'); y += 12
    open(fname, 'w').write(s.out())

if __name__ == '__main__':
    check()
    out = sys.argv[1]
    import os; os.makedirs(out, exist_ok=True)
    cx = lambda c: 130 + 235 * c
    n, o = rung0(); draw('Rung 0: Y = (A and not B) or C', n, o, {'IA': (cx(0), 150), 'IB': (cx(0), 270), 'IC': (cx(0), 390), 'G1': (cx(1), 150), 'D1': (cx(1), 390), 'G2': (cx(2), 270), 'Y': (cx(3), 270)}, f'{out}/rung0.svg', [f'N0={N0} clock, N1={N1} output, N2={N2} input, Ni={NI} inhibit turns.', 'Result appears at Y three phases after the inputs are written.'], 1010, 560)
    n, o = rung1(); draw('Rung 1: one register bit, Q <= LD ? D : Q', n, o, {'LD': (cx(0), 170), 'D': (cx(0), 330), 'O': (cx(1), 150), 'R': (cx(1), 330), 'Q': (cx(2), 240)}, f'{out}/rung1.svg', [f'N0={N0} clock, N1={N1} output, N2={N2} input, Ni={NI} inhibit turns.', 'Q feeds O (recirculating loop) and a probe tap. LD, D from switches.'], 780, 520)
    n, o = rung2(); draw('Rung 2: half adder, S = A xor B, C = A and B', n, o, {'IA': (cx(0), 110), 'IA2': (cx(0), 230), 'IB': (cx(0), 350), 'IB2': (cx(0), 470), 'ONE': (cx(0), 590), 'G1': (cx(1), 110), 'G2': (cx(1), 250), 'DA': (cx(1), 380), 'NB': (cx(1), 520), 'S': (cx(2), 170), 'C': (cx(2), 450)}, f'{out}/rung2.svg', [f'N0={N0} clock, N1={N1} output, N2={N2} input, Ni={NI} inhibit turns.', 'IA,IA2 are written by the two poles of one double-pole switch SW-A, IB,IB2 by SW-B (fan-out limit 2). SW gates the MOSFET (WRG = 5 V gate pulse timed as phi B).'], 780, 760)

def bom(net, outs):
    recv = {}
    for k, (kind, di, inh, dep) in net.items():
        for a in di + inh: recv.setdefault(a, []).append(k)
    inputs = [k for k, v in net.items() if v[0] == 'IN']
    ones = [k for k, v in net.items() if v[0] == 'ONE']
    n_in_w = sum(len(v[1]) + len(v[2]) for v in net.values())
    n_inh = sum(len(v[2]) for v in net.values())
    turns = len(net) * N0 + len(recv) * N1 + len(outs) * N1 + (n_in_w - n_inh) * N2 + n_inh * NI + (len(inputs) + len(ones)) * NW
    wind = len(net) + len(recv) + len(outs) + n_in_w + len(inputs) + len(ones)
    return {'cores': len(net), 'input cores': len(inputs), 'ONE cores': len(ones), 'loops': len(recv), 'windings': wind, 'turns': turns,
            'diodes (x%d per loop)' % ND: len(recv) + len(outs), 'Rt '+RT: len(recv), 'Ls '+LS: len(recv), 'Ls '+LS: len(recv), 'Rw '+RW: len(inputs) + len(ones), 'Rp '+RP: len(outs), 'switches': len(inputs), 'Q MOSFET': len(inputs) + len(ones), 'wire m': round(turns * 0.008, 1)}

if __name__ == '__main__':
    for nm, f in [('rung0', rung0), ('rung1', rung1), ('rung2', rung2)]:
        n, o = f(); b = bom(n, o); print(nm, b)

def wiring(name, net, outs):
    L = [f'{name} wiring list. Every loop: out winding (N1={N1}) -> Ls {LS} -> Rt {RT} -> {ND} diodes in series -> receiver windings in the order shown -> back to the out winding.',
         f'Windings: clock N0={N0} (one series string per phase, pulse 0.34 A), data in N2={N2}, inhibit in Ni={NI} (wound opposite), write Nw={NW}, tap N1={N1}.', '']
    recv = {}
    for k, (kind, di, inh, dep) in net.items():
        for a in di: recv.setdefault(a, []).append((k, f'data N2={N2}'))
        for a in inh: recv.setdefault(a, []).append((k, f'INHIBIT Ni={NI}'))
    for i, (src, rl) in enumerate(recv.items(), 1):
        L.append(f'loop L{i}: out of {src} -> ' + ' -> '.join(f'{k} ({w})' for k, w in rl))
    for k in outs: L.append(f'tap on {k}: out winding N1={N1} -> {ND} diodes -> Rp {RP} to the probe')
    for k, v in net.items():
        if v[0] == 'IN': L.append(f'write {k}: +9 V -> Rw {RW} -> {k} write winding Nw={NW} -> MOSFET Q drain..source -> ground; Q gate from the WRG pulse through the switch (gate pulldown 100k)')
        if v[0] == 'ONE': L.append(f'write {k}: +9 V -> Rw {RW} -> {k} write winding Nw={NW} -> MOSFET Q -> ground; Q gate straight from WRG (no switch: always ONE)')
    for ph, nm in ((0, 'A'), (1, 'B')):
        L.append(f'clock string {nm}: ' + ' -> '.join(k for k, v in net.items() if v[3] % 2 == ph))
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    for nm, f in [('rung0', rung0), ('rung1', rung1), ('rung2', rung2)]:
        n, o = f(); open(f'{sys.argv[1]}/{nm}_wiring.txt', 'w').write(wiring(nm, n, o))
