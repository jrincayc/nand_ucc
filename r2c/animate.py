#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Animation of the R2c quine copying itself (Figure 14 of replicators_report, as a video).

  python3 r2c/animate.py --out /tmp/r2c_anim --video /tmp/r2c_anim/r2c.webm   every frame and the video (needs ffmpeg)
  python3 r2c/animate.py --out /tmp/r2c_anim --frames 0,400,1200              a few pictures
  python3 r2c/animate.py --out /tmp/r2c_anim --check                          compare the animated board with the simulator's final state

Needs Python 3 with numpy and Pillow, and the simulator:  (cd rndp && cargo build --release)

Method.  The first run builds the seed world (rndp_layout/tools/make_seed.py) and runs it in rndp for 20 M ticks with --cmd-log, which
writes one line per executed arm command with its tick (about 10 minutes; kept as cmd.log in --out and used again).  Every frame shows
exactly what the arms had built by that frame's tick: nothing is interpolated or invented.  The playing speed changes from phase to
phase (SHOTS below) and is printed in the picture.  The magenta marks (newest commands, and the line from the arm that gave them) are
drawn for the viewer; the arm in this world is a fixed part that acts at a distance.
Colours and part sizes are those of replicators_report/tools/render.py.
"""
import argparse, math, multiprocessing, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "replicators_report", "tools"))
import render as R

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--out", default="r2c_anim", help="directory for the simulator files and the pictures")
p.add_argument("--frames", help="comma list of frame numbers to draw (default all)")
p.add_argument("--video", metavar="FILE", help="make a video (.webm or .mp4) from all the pictures with ffmpeg")
p.add_argument("--fps", type=int, default=30)
p.add_argument("--size", default="1920x1080", help="picture size; the layout is designed for 16:9")
p.add_argument("--speed", type=float, default=1.0, help="2 = half as long, 0.5 = twice as long (default length about 60 s)")
p.add_argument("--jobs", type=int, default=os.cpu_count(), help="processes drawing pictures")
p.add_argument("--rndp", default=os.path.join(ROOT, "rndp", "target", "release", "rndp"), help="the simulator")
p.add_argument("--rerun", action="store_true", help="run the simulator again even if cmd.log exists")
p.add_argument("--check", action="store_true", help="compare all parts, tracks and vias with the simulator's final state, then stop")
p.add_argument("--list", action="store_true", help="print the shots and stop")
a = p.parse_args()
W, H = (int(v) for v in a.size.split("x"))
U = H / 1080                                    # all screen sizes below are for 1080 lines
os.makedirs(a.out, exist_ok=True)
f_ = lambda n: os.path.join(a.out, n)

STEPS = 20_000_000
DX = 262                                        # distance from a machine to its child, cells
X0, Y0 = 36, 38                                 # top left cell of the seed machine
NAMES = ["parent", "child", "grandchild", "great-grandchild"]

# ---------------------------------------------------------------- the simulator run
def simulate():
    if not os.path.exists(a.rndp): sys.exit(f"{a.rndp} not found: (cd rndp && cargo build --release), or give --rndp")
    L = os.path.join(ROOT, "rndp_layout")
    subprocess.run([sys.executable, f"{L}/tools/make_seed.py", f"{L}/data/work_r2.nl", f"{L}/data/r2c_p5.lay", os.path.join(HERE, "outc", "rom.bin"), a.out], check=True)
    subprocess.run([a.rndp, "--rom", "on", "--ram", "on", "--layers", "2", "--build", f_("seed.build"), "--steps", "40", "--save", f_("s1.state")],
                   check=True, stdout=subprocess.DEVNULL)
    if os.path.exists(f_("cmd.log")): os.remove(f_("cmd.log"))          # rndp appends
    print(f"running rndp for {STEPS:,} ticks (about 10 minutes) ..."); sys.stdout.flush()
    subprocess.run([a.rndp, "--world", f_("s1.state"), "--build", f_("run.build"), "--steps", str(STEPS), "--cmd-log", f_("cmd.log"), "--save", f_("gen1.state")], check=True)

if a.rerun or not (os.path.exists(f_("cmd.log")) and os.path.exists(f_("gen1.state"))): simulate()      # gen1.state is written last

# ---------------------------------------------------------------- commands: (tick, machine being built, op, data)
#   op 'part': (kind, x, y, w, h)   'rom': None   'seg': (layer, x0, y0, x1, y1)   'via': (x, y)
def read_seed():
    w = R.World()
    for n in ("seed.build", "run.build"):
        v = R.load(f_(n)); w.parts += v.parts; w.segs += v.segs; w.vias += v.vias
    return [(0, 0, "part", q) for q in w.parts]+[(0, 0, "seg", q) for q in w.segs]+[(0, 0, "via", q) for q in w.vias]

LINE = re.compile(r"t(\d+) arm(\d+) (\w+) A=\((-?\d+),(-?\d+)\) B=\((-?\d+),(-?\d+)\) kind=(\d+) angle=(\d+) val=(\d+) -> (\w+)")
def read_log():
    out = []
    for line in open(f_("cmd.log")):
        m = LINE.match(line)
        if not m or m[11] != "ok": sys.exit("unexpected line in cmd.log: "+line)
        t, arm, ax, ay, bx, by, kind, ang, val = (int(m[i]) for i in (1, 2, 4, 5, 6, 7, 8, 9, 10))
        if m[3] == "place": out.append((t, arm+1, "part", (kind, ax, ay)+R.footprint(kind, ang, val)))
        elif m[3] == "rom": out.append((t, arm+1, "rom", None))
        elif m[3] == "track": out.append((t, arm+1, "seg", (val, min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))))
        elif m[3] == "via": out.append((t, arm+1, "via", (ax, ay)))
        else: sys.exit("unknown command in cmd.log: "+line)
    return out

SEED, LOG = read_seed(), read_log()
CMDS = SEED+LOG
TICKS = np.array([c[0] for c in CMDS])
PHASE = {"part": "placing parts", "rom": "programming ROM", "seg": "laying copper", "via": "laying copper"}
def span(g, phase):
    t = [c[0] for c in LOG if c[1] == g and PHASE[c[2]] == phase]
    return (t[0], t[-1], len(t)) if t else None
SPAN = {(g, ph): span(g, ph) for g in (1, 2, 3) for ph in ("placing parts", "programming ROM", "laying copper")}
FULL = {ph: SPAN[1, ph][2] for ph in ("placing parts", "programming ROM", "laying copper")}      # commands of a whole phase
ROMBOX = [next(c[3] for c in CMDS if c[2] == "part" and c[3][0] == 2 and c[1] == g) for g in range(4)]
RUN = [c for c in CMDS if c[1] == 1][-sum(1 for _ in open(f_("run.build"))):]         # the child's RUN wire: its last commands
ARMS = [next((c[3][1]+c[3][3]/2, c[3][2]+c[3][4]/2) for c in CMDS if c[2] == "part" and c[3][0] == 3 and c[1] == g) for g in range(4)]

def check():
    """every part, copper cell run and via of the animation against the simulator's saved world"""
    s = R.load(f_("gen1.state"))
    def cells(segs): return {(l, x, y) for l, x0, y0, x1, y1 in segs for x in range(x0, x1+1) for y in range(y0, y1+1)}
    ok = True
    for name, mine, theirs in (("parts", {c[3] for c in CMDS if c[2] == "part"}, set(s.parts)),
                               ("copper cells", cells(c[3] for c in CMDS if c[2] == "seg"), cells(s.segs)),
                               ("vias", {c[3] for c in CMDS if c[2] == "via"}, set(s.vias))):
        print(f"{name:13s} animation {len(mine):7,}  simulator {len(theirs):7,}  different {len(mine ^ theirs)}"); ok &= mine == theirs
    print("CHECK PASS" if ok else "CHECK FAIL"); return ok
if a.check: sys.exit(0 if check() else 1)

# ---------------------------------------------------------------- the shots: seconds, last tick, exponent of the time curve, caption
n_part = {k: sum(1 for c in SEED if c[2] == "part" and c[3][0] == k) for k in range(5)}
n_seg, n_via = (sum(1 for c in LOG if c[1] == 1 and c[2] == o) for o in ("seg", "via"))
end = lambda g, ph: SPAN[g, ph][1]
P, M, C = "placing parts", "programming ROM", "laying copper"
SHOTS = [
    (4.0, 0, 1, f"R2c: a computer made of {n_part[0]:,} NAND gates and {n_part[1]} flip-flops, plus a ROM, a RAM and a robot arm"),
    (10.0, end(1, P), 1.7, f"1. Its program drives the arm to place all {FULL[P]:,} parts of a copy"),
    (4.0, end(1, M), 1, f"2. It copies its own program into the child\u2019s ROM, one byte at a time ({FULL[M]:,} nonzero bytes)"),
    (20.0, RUN[0][0]-1, 1, f"3. It lays the copper: {n_seg:,} tracks and {n_via:,} vias on two layers"),
    (3.5, end(1, C)+80, 1, "4. The last wire is RUN. The child leaves reset and starts its own copy"),
    (3.5, end(2, P), 1, "The child places the grandchild\u2019s parts ..."),
    (1.5, end(2, M), 1, "... copies the same program ..."),
    (7.0, end(2, C), 1, "... and lays the same copper"),
    (2.5, min(end(3, P), STEPS), 1, "The grandchild starts on the great-grandchild"),
    (1.0, STEPS, 1, "The grandchild starts on the great-grandchild"),
    (4.0, STEPS, 1, f"Each generation takes {SPAN[2, P][0]-SPAN[1, P][0]:,} ticks. Each finished copy is identical to its parent"),
]
SHOTS = [(s/a.speed, t, e, c) for s, t, e, c in SHOTS]
# camera: (seconds, centre x, centre y, pixels per cell at 1080 lines); eased between
VIEW = (96, 950)                                # the world is drawn between these screen lines (1080)
T_ = np.cumsum([0]+[s[0] for s in SHOTS])
CAM = [(0, 156, 157, 2.9), (T_[1]-1.2/a.speed, 156, 157, 2.9), (T_[1]+0.8/a.speed, 232, 107, 5.0), (T_[1]+4.0/a.speed, 232, 107, 5.0),
       (T_[1]+8.0/a.speed, 287, 157, 2.9), (T_[5]-0.3/a.speed, 287, 157, 2.9), (T_[5]+2.7/a.speed, 549, 160, 1.78), (T_[-1], 549, 160, 1.78)]

def frame_table():
    fr = []; t0 = 0
    n_done = 0
    for i, (sec, t1, ex, cap) in enumerate(SHOTS):
        n = round(T_[i+1]*a.fps)-n_done; n_done += n
        for k in range(n):
            u = (k+1)/n; fr.append((t0+(t1-t0)*u**ex, i))
        t0 = t1
    return fr
FR = frame_table()
def camera(i):
    s = i/a.fps
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(CAM, CAM[1:]):
        if s <= t1:
            u = (s-t0)/(t1-t0) if t1 > t0 else 1; u = u*u*(3-2*u)
            z = z0*(z1/z0)**u
            # the centre follows the zoom so that the picture does not swing
            v = u if abs(z1-z0) < 1e-9 else (1/z-1/z0)/(1/z1-1/z0)
            return x0+(x1-x0)*v, y0+(y1-y0)*v, z
    return CAM[-1][1:]
if a.list:
    for i, s in enumerate(SHOTS): print(f"{T_[i]:5.1f} s  frame {round(T_[i]*a.fps):5d}  to tick {s[1]:>10,}  {s[3]}")
    print(f"{T_[-1]:5.1f} s  {len(FR)} frames"); sys.exit()

# ---------------------------------------------------------------- the board, S pixels per cell, as an index picture (part colour + copper bits)
S = 8
BX, BY, BW, BH = -190, -110, 1320, 540          # cells covered; every camera view must lie inside
BG, MARK, INK, INK2 = (251, 250, 247), (214, 0, 122), (11, 11, 11), (82, 81, 78)
rgb = lambda h: np.array(R.hex2rgb(h))
def make_lut():
    base = [np.array(BG, float)]+[rgb(R.PART_FILL[k])*0.85+255*0.15 for k in range(6)]+[rgb("#333333")]
    lut = np.zeros((64, 3), np.uint8)
    for i in range(64):
        c = base[i & 7]
        if i & 8: c = c*0.1+rgb(R.L_COL[0])*0.9
        if i & 16: c = c*0.15+rgb(R.L_COL[1])*0.85
        if i & 32: c = rgb(R.VIA_COL)
        lut[i] = np.round(c)
    return lut
LUT = make_lut()
VIA = np.array([[0, 1, 1, 1, 1, 0]]+[[1]*6]*4+[[0, 1, 1, 1, 1, 0]], np.uint8)*32

def box(op, d):
    """board pixels (x0, y0, x1, y1) covered by a command"""
    if op == "part": k, x, y, w, h = d; return (x-BX)*S, (y-BY)*S, (x+w-BX)*S, (y+h-BY)*S
    if op == "seg": l, x0, y0, x1, y1 = d; return (x0-BX)*S+2, (y0-BY)*S+2, (x1-BX)*S+6, (y1-BY)*S+6
    x, y = d; return (x-BX)*S+1, (y-BY)*S+1, (x-BX)*S+7, (y-BY)*S+7

class Board:
    def __init__(self):
        self.idx = np.zeros((BH*S, BW*S), np.uint8)
        self.rgb = np.empty((BH*S, BW*S, 3), np.uint8); self.rgb[:] = BG
        self.n = 0; self.rom = [0]*4
    def advance(self, tick):
        n = int(np.searchsorted(TICKS, tick, side="right"))
        for t, g, op, d in CMDS[self.n:n]:
            if op == "rom": self.rom[g] += 1; continue
            x0, y0, x1, y1 = box(op, d); r = self.idx[y0:y1, x0:x1]
            if op == "part":
                cu = r & 0xF8; r[:] = 7; r[1:-1, 1:-1] = d[0]+1; r |= cu
            elif op == "seg": r |= 8 << d[0]
            else: r |= VIA
            self.rgb[y0:y1, x0:x1] = LUT[r]
        self.n = n

# ---------------------------------------------------------------- one picture
def font(size, bold=False):
    for n in (("LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf") if bold else ("LiberationSans-Regular.ttf", "DejaVuSans.ttf", "Arial.ttf")):
        try: return ImageFont.truetype(n, round(size*U))
        except OSError: pass
    return ImageFont.load_default(round(size*U))
FONT = {k: font(*v) for k, v in dict(title=(40, 1), name=(27, 1), small=(21, 0), cap=(33, 0), num=(33, 1), leg=(21, 0)).items()}
FADE = max(4, round(a.fps*0.35))                # frames a new command stays marked

def status(g, tick, n):
    """what machine g is doing or what is being done to it -> (text, fraction of its building done or None)"""
    if g and tick < SPAN[g, P][0]: return None
    if g == 0 or (SPAN[g, C] and tick >= SPAN[g, C][1]):
        last = SPAN.get((g+1, C)) if g < 3 else None
        first = SPAN.get((g+1, P)) if g < 3 else None
        if g == 0 and tick < 41: return "complete, held in reset", None
        if last and tick >= last[1] and g+1 < 3: return "copy finished", None
        return "running, building the "+NAMES[g+1] if first else "running", None
    ph = C if SPAN[g, C] and tick >= SPAN[g, C][0] else M if SPAN[g, M] and tick >= SPAN[g, M][0] else P
    t0, t1, _ = SPAN[g, ph]
    k = sum(1 for t, gg, op, d in CMDS[len(SEED):n] if gg == g and PHASE[op] == ph)
    return f"{ph}  {k:,} / {FULL[ph]:,}", k/FULL[ph]

def draw(i, board, path):
    tick, shot = FR[i]
    board.advance(tick)
    cx, cy, z = camera(i); vh = VIEW[1]-VIEW[0]
    w, h = 1080*W/H/z, vh/z                     # cells seen
    x0, y0 = cx-w/2, cy-h/2
    assert BX <= x0 and x0+w <= BX+BW and BY <= y0 and y0+h <= BY+BH, "the view leaves the board: enlarge BX, BY, BW, BH"
    # crop of the board (a copy, so that the marks can be drawn on it)
    px0, py0 = max(0, math.floor((x0-BX)*S)), max(0, math.floor((y0-BY)*S))
    px1, py1 = min(BW*S, math.ceil((x0+w-BX)*S)), min(BH*S, math.ceil((y0+h-BY)*S))
    crop = board.rgb[py0:py1, px0:px1].copy()
    q = S/z                                     # board pixels per screen pixel (1080)
    # the ROM of a machine fills up while it is programmed
    for g in range(1, 4):
        k, x, y, rw, rh = ROMBOX[g]
        if board.rom[g] < FULL[M] and tick >= SPAN[g, P][0]:
            bx0, by0, bx1, by1 = box("part", ROMBOX[g]); f = round(bx0+2+(bx1-bx0-4)*board.rom[g]/FULL[M])
            crop[max(0, by0+2-py0):max(0, by1-2-py0), max(0, f-px0):max(0, bx1-2-px0)] = (225, 238, 229)
    # newest commands
    lo = len(SEED); newest = None
    for back in range(FADE, 0, -1):
        if i-back+1 < 1: continue
        n0, n1 = (int(np.searchsorted(TICKS, FR[j][0], side="right")) for j in (i-back, i-back+1))
        al = (1-(back-1)/FADE)*0.9
        for t, g, op, d in CMDS[max(lo, n0):max(lo, n1)]:
            b = box(op, d) if op != "rom" else box("part", ROMBOX[g])
            m = round((1.6 if op != "rom" else 1.0)*q)
            if op == "rom" and back > 1: continue
            r = crop[max(0, b[1]-m-py0):max(0, b[3]+m-py0), max(0, b[0]-m-px0):max(0, b[2]+m-px0)]
            if op == "rom":                      # a frame round the ROM only
                e = max(1, round(2*q)); keep = r[e:-e, e:-e].copy(); r[:] = MARK; r[e:-e, e:-e] = keep
            elif r.size: r[:] = (r*(1-al)+np.array(MARK)*al).astype(np.uint8)
    if SHOTS[shot][1] == end(1, C)+80:          # the RUN wire stays marked during its shot
        for t, g, op, d in RUN:
            if t > tick: continue
            b = box(op, d); m = round(1.6*q)
            crop[max(0, b[1]-m-py0):max(0, b[3]+m-py0), max(0, b[0]-m-px0):max(0, b[2]+m-px0)] = MARK
    k = board.n-1
    im = Image.fromarray(crop)
    if k >= lo and TICKS[k] > tick-60_000 and shot < len(SHOTS)-1:
        t, g, op, d = CMDS[k]; ax, ay = ARMS[g-1]
        b = box(op, d) if op != "rom" else box("part", ROMBOX[g])
        dr = ImageDraw.Draw(im); lw = max(1, round(1.8*q))
        dr.line([((ax-BX)*S-px0, (ay-BY)*S-py0), ((b[0]+b[2])/2-px0, (b[1]+b[3])/2-py0)], fill=(226, 90, 165), width=lw)
    # to the screen
    out = Image.new("RGB", (W, H), (255, 255, 255)); d_ = ImageDraw.Draw(out)
    vy0, vH = round(VIEW[0]*U), round(vh*U)
    out.paste(BG, (0, vy0, W, vy0+vH))
    fx0, fy0 = (x0-BX)*S-px0, (y0-BY)*S-py0
    out.paste(im.resize((W, vH), Image.BILINEAR, box=(fx0, fy0, min(im.width, fx0+w*S), min(im.height, fy0+h*S))), (0, vy0))
    sx = lambda x: (x-x0)*z*U
    sy = lambda y: vy0+(y-y0)*z*U
    if SHOTS[shot][1] == end(1, C)+80:          # a ring round the RUN wire, which is only a few cells long
        bs = [box(op, d) for t, g, op, d in RUN]
        rx, ry = (min(b[0] for b in bs)+max(b[2] for b in bs))/2/S+BX, (min(b[1] for b in bs)+max(b[3] for b in bs))/2/S+BY
        rr = (max(max(b[2] for b in bs)-min(b[0] for b in bs), max(b[3] for b in bs)-min(b[1] for b in bs))/2/S*z+22)*U
        d_.ellipse((sx(rx)-rr, sy(ry)-rr, sx(rx)+rr, sy(ry)+rr), outline=MARK, width=round(4*U))
        d_.text((sx(X0+DX+248), sy(ry)), "RUN", font=FONT["name"], fill=MARK, anchor="lm")
    # names and states above the machines
    for g in range(4):
        st = status(g, tick, board.n)
        if not st: continue
        tx, ty = max(sx(X0+DX*g), 24*U), sy(Y0)-74*U
        d_.text((tx, ty), NAMES[g], font=FONT["name"], fill=INK)
        d_.text((tx, ty+32*U), st[0], font=FONT["small"], fill=INK2)
        if st[1] is not None:
            bw = 240*z*U; by = ty+61*U
            d_.rectangle((sx(X0+DX*g), by, sx(X0+DX*g)+bw, by+4*U), fill=(226, 224, 218))
            if st[1] > 0: d_.rectangle((sx(X0+DX*g), by, sx(X0+DX*g)+bw*st[1], by+4*U), fill=MARK)
    # title, clock, caption, legend
    d_.text((32*U, 48*U), "R2c copying itself", font=FONT["title"], fill=INK, anchor="lm")
    d_.text((W-32*U, 34*U), f"tick {int(tick):,}", font=FONT["num"], fill=INK, anchor="rm")
    v = (FR[i][0]-FR[max(0, i-1)][0])*a.fps
    pace = "paused" if v == 0 else f"playing {v/1e6:.2f} M ticks per second" if v > 1e4 else f"playing {v:,.0f} ticks per second"
    d_.text((W-32*U, 70*U), pace, font=FONT["small"], fill=INK2, anchor="rm")
    d_.line((0, vy0, W, vy0), fill=(205, 203, 196)); d_.line((0, vy0+vH, W, vy0+vH), fill=(205, 203, 196))
    d_.text((32*U, 988*U), SHOTS[shot][3], font=FONT["cap"], fill=INK, anchor="lm")
    x = 32*U; y = 1044*U
    items = [(R.PART_FILL[k], R.KIND_NAMES[k]) for k in range(5)]+[(R.L_COL[0], "copper layer 0"), (R.L_COL[1], "copper layer 1"), (R.VIA_COL, "via"), ("#%02x%02x%02x" % MARK, "just built")]
    for col, name in items:
        if name == "via": d_.ellipse((x+3*U, y-7*U, x+17*U, y+7*U), fill=col)
        elif "layer" in name: d_.rectangle((x-6*U, y-4*U, x+20*U, y+4*U), fill=col)
        else: d_.rectangle((x, y-9*U, x+18*U, y+9*U), fill=col)
        d_.text((x+27*U, y), name, font=FONT["leg"], fill=INK2, anchor="lm")
        x += 27*U+d_.textlength(name, font=FONT["leg"])+34*U
    out.save(path, compress_level=1)

def worker(todo):
    b = Board()
    for n, i in enumerate(todo):
        draw(i, b, f_(f"f{i:04d}.png"))
        if n % 100 == 0: print("frame", i, "of", len(FR)); sys.stdout.flush()

if __name__ == "__main__":
    todo = sorted(int(v) for v in a.frames.split(",")) if a.frames else list(range(len(FR)))
    if not a.frames:                            # pictures left from a longer run would end up in the video
        for n in os.listdir(a.out):
            if re.fullmatch(r"f\d{4,}\.png", n): os.remove(f_(n))
    jobs = max(1, min(a.jobs or 1, len(todo)))
    part = [list(c) for c in np.array_split(todo, jobs)]
    if jobs == 1: worker(todo)
    else:
        ps = [multiprocessing.get_context("fork").Process(target=worker, args=(c,)) for c in part]
        [q.start() for q in ps]; [q.join() for q in ps]
        if any(q.exitcode for q in ps): sys.exit("a drawing process failed")
    if a.video:
        if a.frames: sys.exit("--video needs all the pictures: leave out --frames")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", f_("f%04d.png"),
                        "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                        *(["-c:v", "libvpx-vp9", "-crf", "34", "-b:v", "0", "-row-mt", "1", "-cpu-used", "3", "-pix_fmt", "yuv420p"] if a.video.endswith(".webm")
                          else ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p"]), a.video], check=True)
        print("wrote", a.video)
