#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Close-up animation of the lathe making a part for the arm: the bronze lift nut (parts/lift_nut.py, Tr20x4).

  python animate_lathe.py --out /tmp/lathe --video /tmp/lathe/lathe.webm    every frame and the video (needs ffmpeg)
  python animate_lathe.py --out /tmp/lathe --frames 200,900                 a few pictures
  python animate_lathe.py --out /tmp/lathe --list                           the shots and their frame numbers
  python animate_lathe.py --out /tmp/lathe --check                          compare the moved parts with the real part builders, then stop

It complements animate.py (the arm loading and unloading a bar).  Shown here: the key turning the chuck worm, the cam ring and the jaws;
the half nut; the dog collar that chooses the lead screw drive; the spindle drive and both stages of the thread gearbox turning and
shifting; the turret lifting and indexing; facing, turning, drilling, boring, screw cutting and parting off.

What is exact: every part is the CadQuery part, moved rigidly.  All gear, worm, screw and dog ratios and directions are computed, so the
saddle moves only as far as the lead screw turns, and the thread is cut by the real train (spindle 1 turn : screw 1 turn : 4 mm).
The stock is a radius table cut by the real nose positions of the tools (bit: z = saddle + 90, radius = c + 10).
What is not: speeds and times (captions say time-lapse).  Tools other than the turning bit are not drawn in the design; the drill, boring
bar, thread tool and parting blade here are this script's (eleven machining and indexing poses were tested with lathe.overlaps(): no clash), and so are the motor belt, the belt
lacings and the threads of the plain-modelled screws.  Changing the tool in the boring holder, and holding the bar while the key turns the chuck
(the one arm cannot hold both), are not solved in the design: the film cuts over the first and simply shows the bar in place for the second.

Gear shifting: a cluster moves 14 mm (22 in the spindle drive) but the next pair meets after 2 mm, so for most of the travel BOTH pairs are in
mesh.  The cluster only slides through at shaft angles where both pairs line up; shift_angle() finds the nearest one and the film jogs to it.
"""
import argparse, math, multiprocessing, os, pickle, re, subprocess, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--out", default="lathe_anim", help="directory for the pictures and the part cache")
p.add_argument("--frames", help="comma list of frame numbers to draw (default all)")
p.add_argument("--video", metavar="FILE", help="make a .webm or .mp4 from all the pictures with ffmpeg")
p.add_argument("--fps", type=int, default=30)
p.add_argument("--size", default="1920x1080")
p.add_argument("--jobs", type=int, default=os.cpu_count())
p.add_argument("--rebuild", action="store_true", help="ignore the part cache (building it takes 3 to 4 minutes)")
p.add_argument("--list", action="store_true"); p.add_argument("--check", action="store_true")
a = p.parse_args()
W, H = (int(v) for v in a.size.split("x")); U = H/1080
os.makedirs(a.out, exist_ok=True)

# ---------------------------------------------------------------- numbers taken from the design
NOSE_Z, NOSE_R = 90.0, 10.0              # turning bit nose: z = zc + 90, radius = c + 10 (lathe.py: turret, "bit")
BORE_X = 13.0                            # axis of the boring holder: x = c + 13
HOLD_FRONT = 67.0                        # front of the boring holder: z = zc + 67
BLADE_Z = (57.0, 60.0)                   # parting blade: z = zc + 57..60
OV, BLADE = 75.0, 24.5                   # overhang of drill and boring bar; of the parting blade
LEAD = 4.0
R_OPEN, D_BAR = 50.0, 62.0
R_SHUT = D_BAR/2-2                       # jaw pin radius with the outer step on the bar (CHUCK.md)
FREE, BACK = -166.0, -57.0               # bar: free end, end inside the jaws
ZB, ZF = -165.0, -105.0                  # finished nut: body end and flange back
SHOULDER = ZB+48.0                       # flange 12 thick
R_BODY, R_FL, R_MINOR, R_MAJOR = 20.0, 30.0, 8.0, 10.1
AP = 1  # thread stage A position 1 (54:72), B position 1 (32:64) = 1.5 mm pitch, left from the previous job (preload nuts)

# ---------------------------------------------------------------- part cache
def tess(wp, tol=0.12, ang=0.25):
    V, T, n = [], [], 0
    for s in wp.solids().vals():
        v, t = s.tessellate(tol, ang)
        V += [(q.x, q.y, q.z) for q in v]; T += [(i+n, j+n, k+n) for i, j, k in t]; n += len(v)
    return np.array(V, np.float32).reshape(-1, 3), np.array(T, np.int64).reshape(-1, 3)

REF = dict(zc=-330.0, c=0.0)
def build_all(zc, c, nut_open, r, station, drive, ga, gb, sel, lift=0.0):
    import lathe, gearbox, spindle_drive, halfnut, carriage_power
    o = dict(lathe.items(zc, c, nut_open, r, station, 0, drive)); o.update(lathe.turret(zc, c, station, lift))
    o.update(gearbox.items(ga, gb)); o.update(spindle_drive.items(sel)); o.update(halfnut.items(zc, nut_open))
    o.update(carriage_power.fixed()); o.update(carriage_power.moving(zc))
    return o

def key_parts():
    import keyturn
    O = (0, 0, 0)
    return {k: q.rotate(O, (1, 0, 0), -90).rotate(O, (0, 1, 0), 180).translate((102.2, 118, -17)) for k, q in keyturn.keyturner().items()}

def motor_belt():
    import cadquery as cq, spindle_drive as sd
    from parts.drive_plate import C
    def hull(r1, r2):
        (x1, y1), (x2, y2) = C, sd.MOTOR; L = math.dist(C, sd.MOTOR); b = math.atan2(y2-y1, x2-x1); g = math.acos((r1-r2)/L)
        pts = [(x1+r1*math.cos(b+g), y1+r1*math.sin(b+g)), (x2+r2*math.cos(b+g), y2+r2*math.sin(b+g)), (x2+r2*math.cos(b-g), y2+r2*math.sin(b-g)), (x1+r1*math.cos(b-g), y1+r1*math.sin(b-g))]
        w = cq.Workplane().polyline(pts).close().extrude(32)
        for (x, y), q in ((C, r1), (sd.MOTOR, r2)): w = w.union(cq.Workplane().center(x, y).circle(q).extrude(32))
        return w
    return hull(112.5+4, 22.5+4).cut(hull(112.55, 22.55)).translate((0, 0, 364))

def build_cache():
    print("building the parts (3 to 4 minutes) ..."); sys.stdout.flush()
    ref = build_all(REF["zc"], REF["c"], False, R_OPEN, 0, "S", AP, 1, 0)
    dz = build_all(REF["zc"]-50, REF["c"], False, R_OPEN, 0, "S", AP, 1, 0); dc = build_all(REF["zc"], REF["c"]+20, False, R_OPEN, 0, "S", AP, 1, 0)
    ctr = lambda w: np.array(w.val().Center().toTuple())
    out = {}
    for k, q in ref.items():
        if not q.solids().vals(): continue
        fine = k.startswith(("g_", "a_cl", "b_cl", "a0", "a1", "a2", "b0", "b1", "sd_drive", "sd_cl", "jaw", "ring", "body", "worm", "t_", "turning", "parting", "boring", "probe"))
        V, T = tess(q, 0.05 if fine else 0.2, 0.2 if fine else 0.35)
        c0 = ctr(q)
        out[k] = dict(V=V, T=T, dz=np.round((ctr(dz[k])-c0)/-50, 6), dc=np.round((ctr(dc[k])-c0)/20, 6))
    Z3 = np.zeros(3)
    for k, q in key_parts().items(): V, T = tess(q, 0.1); out["K_"+k] = dict(V=V, T=T, dz=Z3, dc=Z3)
    V, T = tess(motor_belt()); out["motor_belt"] = dict(V=V, T=T, dz=Z3, dc=Z3)
    return out

# ---------------------------------------------------------------- gear geometry
from parts.gearbox_plate import S1, S2, S3, IDLER, SCREW
from parts.drive_plate import J, C, SCREW as SCREW_S
from parts.cam_ring import e as RE, R as RR
from spindle_drive import MOTOR
def mesh_turn(prev, zp, zn, p_, q_):
    """same as gearbox.mesh_turn: angle of the driven gear whose teeth sit in the driver's gaps"""
    phi = math.degrees(math.atan2(q_[1]-p_[1], q_[0]-p_[0])); frac = ((phi-prev)/(360/zp)) % 1
    return phi+180+(360/zn)*(0.5+frac)
PAIR = {"s": (((48, 48), (24, 72)), C, J, 22.0), "a": (((63, 63), (54, 72), (77, 49)), S1, S2, 14.0), "b": (((48, 48), (32, 64)), S2, S3, 14.0)}
def misfit(tag, sel, driver, driven):
    """how far the driven gear is from sitting in the driver's gaps, in tooth pitches (-0.5..0.5)"""
    pr, p_, q_, _ = PAIR[tag]; zp, zn = pr[sel]; per = 360/zn
    r = ((driven-mesh_turn(driver, zp, zn, p_, q_)) % per)/per
    return r-1 if r > 0.5 else r
def ring_angle(r):
    """cam ring angle for a jaw pin radius (assembly.py)"""
    t = math.acos((r*r-RE*RE-RR*RR)/(2*RE*RR)); return 90-math.degrees(math.atan2(RR*math.sin(t), RE+RR*math.cos(t)))

# ---------------------------------------------------------------- the simulation: one state per frame
GZ = np.round(np.arange(FREE, BACK+1e-6, 0.1), 3)            # stock table, 0.1 mm along the axis
class Sim:
    def __init__(s):
        s.q = dict(th=0.0, zc=-420.0, c=40.0, r=R_OPEN, det=0.0, key=0.0, keyout=0.0, nut=1.0, crank=90.0, S=0.0, s=0.0, a=14.0*AP, b=14.0, d1=0.0, psi=0.0, d2=0.0, d3=0.0,
                   L=0.0, sl=0.0, tau=0.0, lift=0.1, cl=0.0, part=0.0, spinlab=0.0)
        s.ro = np.full(len(GZ), D_BAR/2, np.float32); s.ri = np.zeros(len(GZ), np.float32); s.td = np.zeros(len(GZ), np.float32); s.z0 = 0.0
        s.tool3 = "drill"; s.frames = []; s.shots = []; s.Ta = mesh_turn(0, 54, 72, S1, S2); s.Tb = mesh_turn(0, 32, 64, S2, S3); s.Ts = mesh_turn(0, 48, 48, C, J)
    # --- shafts.  th spindle = jackshaft = S1 (1:1 each); psi countershaft; d2 shaft S2; d3 drive shaft T; L lead screw; sl stepper sleeve
    def sel(s, t): return round(s.q[t]/PAIR[t][3])
    def spin(s, d):
        q = s.q; (zp, zn) = PAIR["s"][0][s.sel("s")]; q["th"] += d; q["psi"] -= d*zn/zp
        (zp, zn) = PAIR["a"][0][s.sel("a")]; d2 = -d*zp/zn; (zq, zm) = PAIR["b"][0][s.sel("b")]; d3 = -d2*zq/zm
        q["d2"] += d2; q["d3"] += d3
        if q["crank"] == 0: s.screw(d3)
    def screw(s, d):
        """turn the lead screw; with the half nut closed the saddle follows (right-hand, 4 mm)"""
        s.q["L"] += d
        if s.q["nut"] == 0: s.q["zc"] -= LEAD*d/360
    def saddle(s, dz):
        """stepper drive: the sleeve turns the lead screw until the saddle has moved dz"""
        d = -360*dz/LEAD; assert s.q["crank"] == 180 and s.q["nut"] == 0; s.q["sl"] += d; s.screw(d)
    def ratio(s): (a1, a2), (b1, b2) = PAIR["a"][0][s.sel("a")], PAIR["b"][0][s.sel("b")]; return a1/a2*b1/b2
    def abs_angles(s, t):
        q = s.q
        return {"s": (q["psi"], s.Ts+q["th"]), "a": (q["th"], s.Ta+q["d2"]), "b": (q["d2"], s.Tb+q["d3"])}[t]
    def shift_angle(s, t, new):
        """spindle angle to the nearest place (turning in the cutting direction) where the present and the next pair of shifter t are both in mesh"""
        old = s.sel(t); (sp, sn) = PAIR["s"][0][s.sel("s")]; (a1, a2), (b1, b2) = PAIR["a"][0][s.sel("a")], PAIR["b"][0][s.sel("b")]
        rate = {"s": (-sn/sp, 1), "a": (1, -a1/a2), "b": (-a1/a2, a1/a2*b1/b2)}[t]
        dr, dn = s.abs_angles(t); f = lambda x: misfit(t, new, dr+rate[0]*x, dn+rate[1]*x)
        assert abs(misfit(t, old, dr, dn)) < 0.01, (t, misfit(t, old, dr, dn))
        x = 0.0
        while x > -400:
            u, v = f(x), f(x-0.05)
            if abs(u) < 0.25 and u*v <= 0: return x-0.05*abs(u)/max(1e-9, abs(u)+abs(v))
            x -= 0.05
        raise RuntimeError("no shift angle")
    # --- the tools cut the stock table
    def cut(s, mode):
        q = s.q; zt = q["zc"]+NOSE_Z
        if mode == "turn": m = GZ <= zt+0.02; s.ro[m] = np.minimum(s.ro[m], max(0.0, q["c"]+NOSE_R))
        elif mode == "drill":
            tip = q["zc"]+HOLD_FRONT+OV; rr = np.clip((tip-GZ)*math.tan(math.radians(59)), 0, 7.5); s.ri = np.maximum(s.ri, rr.astype(np.float32))
        elif mode == "bore": m = GZ <= q["zc"]+HOLD_FRONT+OV; s.ri[m] = np.maximum(s.ri[m], R_MINOR)
        elif mode == "thread":
            zt = q["zc"]+HOLD_FRONT+OV; m = GZ <= zt+1.5; d = q["c"]+BORE_X+R_MINOR-R_MINOR; s.td[m] = np.maximum(s.td[m], s.depth); s.z0 = zt+LEAD*q["th"]/360
        elif mode == "part": m = (GZ >= q["zc"]+BLADE_Z[0]-.01) & (GZ <= q["zc"]+BLADE_Z[1]+.01); s.ro[m] = np.minimum(s.ro[m], max(0.0, q["c"]+6-BLADE))
    def shot(s, name, cap, sub="", cam=None, **view):
        s.shots.append(dict(name=name, cap=cap, sub=sub, cam=cam, view=view, start=len(s.frames)))
    def caption(s, cap, sub=""): s.shots.append(dict(s.shots[-1], cap=cap, sub=sub, start=len(s.frames), cont=True))
    def run(s, n, /, spin=0.0, cut=None, lin=False, zc=None, thread=None, **to):
        """n frames; spin: degrees per frame (negative = cutting direction) or (first, last); zc: saddle target by the stepper;
        thread: saddle target with the train (the spindle turns as needed); others: eased to the target"""
        q = s.q; fr = {k: q[k] for k in to}; z_from = q["zc"]; tau_from, lift_from = q["tau"], q["lift"]
        for i in range(n):
            t = (i+1)/n; e = t if lin else 0.5-0.5*math.cos(math.pi*t)
            w = spin if not isinstance(spin, tuple) else spin[0]+(spin[1]-spin[0])*t
            if thread is not None:
                dz = z_from+(thread-z_from)*e-q["zc"]; w = -dz*360/LEAD/s.ratio()
            if w: s.spin(w)
            if zc is not None: s.saddle(z_from+(zc-z_from)*e-q["zc"])
            for k, v in to.items(): q[k] = fr[k]+(v-fr[k])*e
            q["S"] = q["L"] if q["crank"] == 180 else q["S"]
            q["w"] = w
            if cut: s.cut(cut)
            s.frames.append(dict(q, tool3=s.tool3, z0=s.z0, shot=len(s.shots)-1, ro=s.ro.copy(), ri=s.ri.copy(), td=s.td.copy()))
    def hold(s, n, spin=0.0): s.run(n, spin)

def program():
    s = Sim(); q = s.q; run, shot = s.run, s.shot
    # cameras: (position, looking at, view angle) at the start and at the end of a shot
    shot("intro", "A lathe made to work without people, making a part for the arm that feeds it", "World_1890-A lathe: about to make the bronze lift nut that carries the arm",
         [((-760, 620, -1250), (60, -60, -60), 30), ((-430, 420, -900), (20, -40, -110), 30)], hide=("K_",))
    s.hold(105)
    shot("chuck", "The chuck closes on a 62 mm bronze bar", "The key turns a worm, the worm turns the cam ring, and three curved slots pull the jaws in together",
         [((120, 130, -470), (8, 8, -35), 26), ((40, 90, -500), (4, 6, -35), 24)], ghost=("body", "back_plate"), stock_alpha=0.28, hide=("t_", "turning", "parting", "probe", "boring", "bit", "TOOL", "cx_", "cross", "K_key_body", "K_key_bracket", "K_key_module", "K_key_bush", "K_cone", "K_pad", "K_stud", "K_post"),
         labels=(("key", lambda q: (60+14*q["keyout"], 68, -17), (150, -70)), ("worm", lambda q: (-12, 76, -17), (-190, -80)), ("cam ring", lambda q: (54, -2, -17), (-170, 190)), ("jaw", lambda q: (0, q["r"]+20, -62), (190, -20))))
    s.hold(20)
    run(185, r=R_SHUT, key=1.0)
    s.caption("The jaws grip the bar", "The worm cannot be driven backwards, so the chuck stays closed when the key leaves")
    s.hold(25); run(30, keyout=1.0); run(25, det=1.0); s.hold(8)
    # lead screw: dog collar to the stepper sleeve, half nut closes
    shot("dogS", "The lead screw is connected to its stepper drive", "A crank swings the fork, and the sliding dog collar drops into the slotted head of the worm wheel's sleeve",
         [((-210, -40, 250), (0, -165, 62), 25), ((-190, -60, 230), (0, -165, 62), 23)], only=DOGVIEW, labels=DOGLAB)
    s.hold(15); run(55, crank=180.0); q["crank"] = 180.0; s.hold(10)
    s.caption("The stepper turns the lead screw slowly through the worm", "22 teeth, three starts: 7.3 turns of the worm for one turn of the screw")
    for _ in range(60): _run_screw(s, 3.0)
    shot("halfnut", "The half nut closes on the lead screw", "A cam with two spiral slots draws the halves together. Now the saddle follows the screw",
         [((-95, -115, -285), (2, -160, -415), 27), ((-85, -120, -290), (2, -160, -415), 25)], only=NUTVIEW,
         labels=(("half nuts", lambda q: (-14-3.5*q["nut"], -150, q["zc"]-25), (-200, -140)), ("cam", lambda q: (10, -139, q["zc"]+32), (250, -60)), ("lead screw", lambda q: (0, -150, q["zc"]+62), (120, 130))))
    s.hold(12); run(50, nut=0.0); q["nut"] = 0.0; run(50, zc=q["zc"]+8, lin=True)
    # spindle starts
    shot("start", "The motor starts: belt, countershaft, gears, jackshaft, belt, spindle", "48:48 teeth are in mesh, the fast range (100 to 300 rpm)",
         [((200, 520, -120), (320, -60, 270), 42), ((240, 500, -60), (325, -65, 275), 39)], only=DRIVEVIEW, labels=DRIVELAB)
    s.hold(12); run(40, spin=(0, -2.6)); s.hold(80, -2.6)
    # facing and turning
    SP = -11.0
    nose = lambda q: (q["c"]+10, 1, q["zc"]+90)
    shot("face", "Facing the end", "The bar turns; the cross slide carries the bit past the centre (time-lapse from here)",
         [((-60, 260, -430), (18, -4, -145), 27), ((-40, 290, -400), (18, -4, -140), 27)], hide=CUTHIDE, labels=(("bit", nose, (-230, -60)),), label_from=0.33, until=75)
    run(30, SP, zc=ZB-NOSE_Z, c=24.0); run(55, SP, "turn", True, c=-10.5); run(8, SP, zc=ZB-NOSE_Z-4)
    shot("turn", "Turning the flange, then the body down to 40 mm", "Six passes. The stepper feeds the saddle through the lead screw",
         [((10, 340, -360), (16, -4, -135), 26), ((-60, 280, -390), (10, -4, -135), 25)], hide=CUTHIDE, labels=(("flange, 60 mm", lambda q: (0, 30, -111), (-250, -130)), ("body, 40 mm", lambda q: (0, max(20, 0), -140), (-330, -60))), label_from=0.72)
    first = True
    for r, zend, n in ((R_FL, ZF+4.0, 70), (27.5, SHOULDER, 42), (25.0, SHOULDER, 36), (22.5, SHOULDER, 34), (20.5, SHOULDER, 34), (R_BODY, SHOULDER, 44)):
        run(10 if not first else 14, SP, c=r-NOSE_R); first = False
        run(n, SP, "turn", True, zc=zend-NOSE_Z); run(7, SP, "turn", c=32.0-NOSE_R); run(12, SP, zc=ZB-NOSE_Z-4)
    run(20, SP, c=40.0, zc=-420.0); run(20, (SP, 0))
    # index to boring
    def index(new_tau, cap, sub, cam):
        shot("index", cap, sub, cam, hide=("K_",), ghost=("t_bridge", "t_strip", "t_cpinion_module", "t_ipinion_module"), labels=(("clamp nut", lambda q: (q["c"]+66, 38, q["zc"]+27-18), (210, -90)), ("index ring, 34 teeth", lambda q: (q["c"]+66-20, 24, q["zc"]+27-26), (-330, -120)), ("index pinion, 19 teeth", lambda q: (q["c"]+66+53, 26, q["zc"]+27), (190, 60))))
        s.hold(10); run(28, lift=4.2, cl=1.0); run(70, tau=new_tau); run(28, lift=0.1, cl=0.0); s.hold(10)
    index(90.0, "The turret changes tools: turning bit to drill", "The clamp nut backs off, the turret rises out of its grooves, turns a quarter, and is clamped again",
          [((330, 250, -700), (100, 0, -390), 26), ((280, 240, -720), (100, 0, -390), 25)])
    # drilling and boring, in section
    SEC = [((-70, 330, -330), (6, -4, -140), 24), ((-60, 330, -300), (6, -4, -136), 22)]
    shot("drill", "Drilling 15 mm, seen in section", "The cutaway is only in the picture: the bar is whole", SEC, hide=CUTHIDE, section=True)
    run(20, (0, SP), zc=-315.0, c=-BORE_X); run(95, SP, "drill", True, zc=-97.0-HOLD_FRONT-OV); run(25, SP, zc=-330.0)
    s.tool3 = "bore"
    shot("bore", "Boring to 16 mm", "The bore must run true with the thread, so a single-point bar follows the drill", SEC[::-1], hide=CUTHIDE, section=True)
    run(12, SP, zc=-315.0, c=0.0-BORE_X); run(80, SP, "bore", True, zc=-99.0-HOLD_FRONT-OV); run(7, SP, c=-BORE_X-1.0); run(20, SP, zc=-330.0); run(22, (SP, 0))
    # change gears
    shot("shiftS", "Slow range for the thread: the spindle stops and its gears are shifted", "A screw moves the fork, and the fork slides the pair of gears along the jackshaft: 48:48 out, 24:72 in",
         [((110, 110, 10), (322, -108, 258), 33), ((130, 120, 20), (322, -108, 258), 31)], only=DRIVEVIEW[:4]+("sh_s_", "SCR_s", "sd_plate1", "sd_sleeve", "counter_pulley"), labels=SHIFTLAB("s"))
    s.hold(15); x = s.shift_angle("s", 1); jog(s, x, 18); run(105, s=22.0); s.hold(15)
    gcam = [((-350, 60, 230), (-72, -118, 375), 38), ((-335, 50, 250), (-72, -118, 375), 36)]
    shot("shiftA", "The thread gearbox is set from 1.5 mm pitch to 4 mm", "Stage A: 54:72 out, 63:63 in", gcam, only=GEARVIEW, labels=SHIFTLAB("a"))
    s.hold(15); x = s.shift_angle("a", 0); jog(s, x, 25); run(85, a=0.0); s.hold(8)
    shot("shiftB", "The thread gearbox is set from 1.5 mm pitch to 4 mm", "Stage B: 32:64 out, 48:48 in. One turn of the spindle is now one turn of the lead screw",
         [((210, -215, 300), (-28, -140, 446), 33), ((200, -205, 310), (-28, -140, 446), 31)], only=GEARVIEW, labels=SHIFTLAB("b"))
    s.hold(15); x = s.shift_angle("b", 0); jog(s, x, 30); run(85, b=0.0); s.hold(8)
    # dog collar S -> T
    shot("dogT", "The lead screw changes from the stepper to the gear train", "The collar leaves the worm wheel's sleeve, the train is jogged until the dogs line up, and the collar slides in",
         [((-190, -60, 230), (0, -165, 80), 24), ((-180, -60, 245), (0, -165, 85), 23)], only=DOGVIEW, labels=DOGLAB)
    s.hold(12); run(35, crank=90.0)
    d = (q["d3"]-q["L"]) % 180; jog(s, -d/s.ratio() if d > 0 else 0, 35); run(35, crank=0.0); q["crank"] = 0.0; s.hold(12)
    # train running with the nut: spindle to screw.  The saddle starts at z_start
    z_end, z_start = -101.0-HOLD_FRONT-OV, ZB-7.0-HOLD_FRONT-OV
    s.tool3 = "thread"
    shot("train", "Now the spindle drives the saddle", "Spindle 40 : 30 : 40, then 63:63, then 48:48, then the dogs. Every turn of the work moves the tool exactly 4 mm",
         [((-430, 170, 20), (-45, -95, 240), 42), ((-400, 130, 0), (-45, -98, 240), 40)], only=GEARVIEW+DOGVIEW+("spindle", "g_"), labels=TRAINLAB)
    zc_target = z_start; d = zc_target-q["zc"]; n = 170
    run(n, thread=zc_target, c=-BORE_X-1.4) if abs(d*90/n) < 4.5 else train_run(s, zc_target, n)
    SEC2 = [((-60, 320, -300), (5, -2, -138), 17), ((-45, 310, -270), (5, -2, -134), 15)]
    shot("thread", "Cutting the thread: trapezoidal, 20 mm, 4 mm pitch", "First pass. The tool feeds by the gear train, then is drawn back and the motor reverses, still in gear", SEC2, hide=CUTHIDE, section=True)
    for k, (dep, n, back) in enumerate(((0.7, 250, 55), (1.2, 75, 30), (1.6, 75, 30), (1.9, 75, 30), (2.1, 90, 30))):
        if k == 1: s.caption("Cutting the thread: trapezoidal, 20 mm, 4 mm pitch", "Each pass goes deeper. The train was never released, so the tool finds the same groove")
        s.depth = dep; run(8, c=dep-BORE_X)
        run(n, cut="thread", lin=True, thread=z_end); run(8, c=-BORE_X-1.4); run(back, thread=z_start)
    s.hold(6)
    # part off
    jump(s, -420.0, 40.0); q["crank"] = 180.0; q["sl"] = q["L"]      # the lead screw goes back to the stepper (not shown): in gear, the turning spindle would drag the saddle along during parting
    index(180.0, "The turret changes tools: boring bar to parting blade", "The same quarter turn again. Four wedge ridges seat in four grooves, so the tool returns to the same place",
          [((280, 240, -720), (100, 0, -390), 25), ((330, 250, -700), (100, 0, -390), 26)])
    shot("part", "Parting off", "A 3 mm blade cuts in behind the flange until it breaks into the bore",
         [((-20, 320, -330), (16, -4, -122), 25), ((-70, 270, -350), (10, -8, -126), 25)], hide=CUTHIDE)
    s.saddle(-162.0-q["zc"]); q["c"] = 58.0; run(25, (0, SP), c=51.5); run(150, SP, "part", True, c=26.2); run(26, (SP*0.6, 0), part=0.42); s.hold(10)
    shot("open", "The key opens the chuck for the next bar", "The worm turns the other way and the jaws slide out together", [((60, 100, -490), (4, 6, -35), 25), ((90, 115, -490), (4, 6, -35), 25)], ghost=("body", "back_plate"), stock_alpha=0.28, hide=s.shots[1]["view"]["hide"], nopart=True)
    zc = q["zc"]; s.spin(round(q["th"]/360)*360.0-q["th"]); q["zc"] = zc-60.0; q["c"] = 40.0      # the spindle is brought to the key position
    run(12, det=0.0); run(18, keyout=0.0); run(70, r=R_OPEN, key=0.0); s.hold(10)
    shot("final", "The finished lift nut", "60 mm long, Tr20x4. It runs on the lift screw and carries the arm's boom. Twenty-two minutes of film time-lapse aside, no hand touched it",
         [((-40, 110, -300), (0, 0, -137), 28), ((-125, 62, -262), (0, 0, -137), 27)], beauty=True)
    s.shots[-1]["sub"] = "Phosphor bronze, 60 mm long, Tr20x4: it runs on the lift screw and carries the arm's boom"
    run(165, 0.0)
    return s

def _run_screw(s, d):
    """one frame of the stepper turning the screw with the half nut open"""
    s.q["sl"] += d; s.screw(d); s.q["S"] = s.q["L"]; s.q["w"] = 0
    s.frames.append(dict(s.q, tool3=s.tool3, z0=s.z0, shot=len(s.shots)-1, ro=s.ro.copy(), ri=s.ri.copy(), td=s.td.copy()))
def jog(s, x, n):
    f0 = 0.0
    for i in range(n):
        f = 0.5-0.5*math.cos(math.pi*(i+1)/n); s.run(1, x*(f-f0)); f0 = f
def train_run(s, zc, n):
    """show the last n frames of the run to zc at 3 degrees of spindle per frame; the rest happens before the shot"""
    q = s.q; d = zc-q["zc"]; pre = d-math.copysign(n*2.8/90*s.ratio(), d)
    s.spin(-pre*90/s.ratio()); q["c"] = -BORE_X-1.4
    s.run(n, lin=True, thread=zc)
def jump(s, zc, c):
    """between shots: rapid by the train, tool clear"""
    s.spin(-(zc-s.q["zc"])*90/s.ratio()); s.q["c"] = c

CUTHIDE = ("K_", "t_bridge", "t_strip", "t_cpinion", "t_ipinion", "cx_")          # the turret drive tower stands between the camera and the cut
DOGVIEW = ("out_shaft", "dog_", "drive_sleeve", "crank", "worm_shaft", "worm_coupling", "WORM3", "coupling", "LEAD", "thrust_sleeve", "sleeve_gear", "drive_shaft", "bracket_ped")
NUTVIEW = ("half_p", "half_n", "nut_cam", "LEAD", "hn_pinion", "hn_rod", "hn_carrier")
DRIVEVIEW = ("sd_drive", "sd_cluster", "jackshaft", "countershaft", "jack_pulley", "counter_pulley", "motor_pulley", "motor", "motor_belt", "flat_belt", "sh_s_", "SCR_s", "pulley", "spindle", "LACE", "sd_plate1", "mot_", "sd_collar", "sd_sleeve")
GEARVIEW = ("g_", "a0_", "a1_", "a2_", "b0_", "b1_", "a_cluster", "b_cluster", "shaft1", "shaft2", "drive_shaft", "sh_a_", "sh_b_", "SCR_a", "SCR_b", "sleeve_s", "plate_b")
DOGLAB = (("dog collar", lambda q: (-14, -146, zk(q)+16), (-60, -170)), ("fork", lambda q: (-32, -172, zk(q)+20), (-330, -40)), ("sleeve of the worm wheel", lambda q: (0, -144, 58), (-420, -120)), ("gear train side", lambda q: (0, -144, 122), (170, -130)), ("crank", lambda q: (-46, -190, 100), (-260, -60)))
DRIVELAB = (("motor", lambda q: (590, 60, 430), (20, -70)), ("countershaft", lambda q: (396, -60, 232), (90, -230)), ("jackshaft", lambda q: (300, -62, 226), (-60, -250)), ("belt to the spindle", lambda q: (150, 0, 150), (-60, -150)))
def SHIFTLAB(t):
    ax, scr, z0, gz = {"s": (J, SCREW_S, 220, 50), "a": (S2, SCREW["a"], 314, 76), "b": (S3, SCREW["b"], 430, 34)}[t]
    drv = {"s": C, "a": S1, "b": S2}[t]; side = {"s": ((40, 250), (-330, -60), (190, -190)), "a": ((-260, 40), (300, 60), (250, -60)), "b": ((-60, 190), (-330, -60), (200, 120))}[t]
    top = {"s": 30, "a": 48, "b": 30}[t]
    return (("sliding gears", lambda q: (ax[0]-(18 if t == "a" else 0), ax[1]+{"s": 49, "a": 38, "b": -30}[t], z0+q[t]+{"s": 12, "a": 4, "b": 4}[t]), side[0]),
            ("fork on its screw", lambda q: (scr[0], scr[1]+10, z0+q[t]+gz), side[1]), ("fixed gears", lambda q: (drv[0], drv[1]+(top*0.8 if t != "b" else -32), {"s": 274, "a": 362, "b": 436}[t]), side[2]))
TRAINLAB = (("spindle gear", lambda q: (0, 29, 290), (-260, -20)), ("stage A", lambda q: (S1[0], S1[1]+46, 320), (-230, 20)), ("stage B", lambda q: (S2[0], S2[1]+20, 468), (250, 130)), ("dog collar", lambda q: (-14, -146, zk(q)+16), (-120, -140)), ("to the lead screw", lambda q: (-8, -152, -20), (-60, -130)))
zk = lambda q: 78+10*math.cos(math.radians(q["crank"]))

# ---------------------------------------------------------------- rigid motion of every part: state -> 4x4 matrix
def T(x, y, z): M = np.eye(4); M[:3, 3] = (x, y, z); return M
def Rot(ax, deg, at):
    """turn about an axis through the point at: ax 0, 1, 2 = x, y, z"""
    c_, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg)); i, j = (ax+1) % 3, (ax+2) % 3
    M = np.eye(4); M[i, i], M[i, j], M[j, i], M[j, j] = c_, -s_, s_, c_; return T(*at) @ M @ T(*[-v for v in at])
SPIN = {"spindle", "back_plate", "ring", "body", "worm", "wbush0", "wbush1", "pulley", "nut0", "nut1", "g_spindle", "jaw0", "jaw1", "jaw2", "pin0", "pin1", "pin2"}
JAW = {f"{n}{i}": an for n in ("jaw", "pin") for i, an in enumerate((90, 210, 330))}
WY = -187.2; TXZ = (66.0, 27.0)
TURRET_UP = {"t_ring", "t_body", "t_dowel0", "t_dowel1", "turning_holder", "probe_holder", "parting_holder", "boring_holder", "bit"}
def pose(k, q, info=None):
    """matrix that takes part k from the reference build to the state q"""
    M = np.eye(4)
    if info is not None: M = T(*(info["dz"]*(q["zc"]-REF["zc"])+info["dc"]*(q["c"]-REF["c"])))
    if k in SPIN or k == "STOCK":
        M = Rot(2, q["th"], (0, 0, 0))
        if k in JAW:                                 # chuck frame is turned 180 degrees about y: angle a -> 180 - a
            an = math.radians(180-JAW[k]); d = q["r"]-R_OPEN; M = M @ T(d*math.cos(an), d*math.sin(an), 0)
        if k == "ring": M = M @ Rot(2, -(ring_angle(q["r"])-ring_angle(R_OPEN)), (0, 0, 0))
        if k == "worm": M = M @ Rot(0, -60*(ring_angle(q["r"])-ring_angle(R_OPEN)), (0, 68, -17))
        return M
    if k in ("plunger", "detent_disc"): return T(8.5*q["det"], 0, 0)
    if k.startswith("K_"):
        M = T(70*q["keyout"], 0, 0)
        return M @ Rot(0, -60*(ring_angle(q["r"])-ring_angle(R_OPEN)), (0, 68, -17)) if k in ("K_key_shaft", "K_key_key") else M
    if k == "g_idler": return Rot(2, -q["th"]*40/30, (*IDLER, 0))
    if k in ("g_input", "shaft1", "a0_drive", "a1_drive", "a2_drive") or k.startswith(("collar_s1", "sleeve_s1")) or k == "sleeve_in": return Rot(2, q["th"], (*S1, 0))
    if k == "a_cluster": return T(0, 0, q["a"]-14*AP) @ Rot(2, q["d2"], (*S2, 0))
    if k in ("shaft2", "b0_drive", "b1_drive") or k.startswith(("collar_s2", "sleeve_s2")): return Rot(2, q["d2"], (*S2, 0))
    if k == "b_cluster": return T(0, 0, q["b"]-14) @ Rot(2, q["d3"], (*S3, 0))
    if k in ("drive_shaft", "dog_hub") or k.startswith(("collar_s3", "sleeve_s3")): return Rot(2, q["d3"], (0, -160, 0))
    if k == "sd_cluster": return T(0, 0, q["s"]) @ Rot(2, q["th"], (*J, 0))
    if k in ("jackshaft", "jack_pulley") or k.startswith(("sd_collar_j", "sd_sleeve_j")): return Rot(2, q["th"], (*J, 0))
    if k in ("countershaft", "counter_pulley", "sd_drive0", "sd_drive1") or k.startswith(("sd_collar_c", "sd_sleeve_c")): return Rot(2, q["psi"], (*C, 0))
    if k == "motor_pulley": return Rot(2, q["psi"]*5, (*MOTOR, 0))
    for t, scr, z0 in (("s", SCREW_S, 0.0), ("a", SCREW["a"], 14.0*AP), ("b", SCREW["b"], 14.0)):
        if k == f"sh_{t}_fork": return T(0, 0, q[t]-z0)
        if k in (f"sh_{t}_screw", "SCR_"+t): return Rot(2, -120*(q[t]-z0), (*scr, 0))
    if k in ("out_shaft", "coupling", "LEAD"): return Rot(2, q["L"], (0, -160, 0))
    if k == "dog_collar": return T(0, 0, zk(q)-68) @ Rot(2, q["L"], (0, -160, 0))
    if k == "crank_fork": return T(0, 0, zk(q)-68)
    if k == "drive_sleeve": return Rot(2, q["sl"], (0, -160, 0))
    if k in ("worm_shaft", "worm_coupling", "worm_collar", "WORM3"): return Rot(0, -q["sl"]*22/3, (0, WY, 36))
    if k in ("crank", "crank_pin", "crank_shaft", "crank_coupling"): return Rot(0, 180-q["crank"], (0, WY, 94))
    if k in ("half_p", "half_n"): return M @ T(3.5*q["nut"]*(1 if k == "half_p" else -1), 0, 0)
    if k == "nut_cam": return M @ Rot(2, -60*q["nut"], (0, -160, 0))
    if k in ("hn_rod", "hn_pinion"): return M @ Rot(2, 60*q["nut"]*46/16, (28.095, -173.1, 0))
    ax = (REF["c"]+TXZ[0], 0, REF["zc"]+TXZ[1])
    if k in ("cross_screw", "x_cpl"): return M @ Rot(0, -120*(q["c"]-REF["c"]), (0, -83, REF["zc"]))
    if k in TURRET_UP or k.startswith("TOOL"): return M @ T(0, q["lift"]-0.1, 0) @ Rot(1, q["tau"], ax)
    if k == "t_nut": return M @ T(0, 4.5*q["cl"], 0) @ Rot(1, 810*q["cl"], ax)
    if k == "t_cpinion": return M @ Rot(1, -810*q["cl"]*26/16, (ax[0]+0*31.5, 0, ax[2]-31.5)) if False else M @ Rot(1, -810*q["cl"]*26/16, pin_axis("t_cpinion"))
    if k == "t_ipinion": return M @ Rot(1, -q["tau"]*34/19, pin_axis("t_ipinion"))
    if k.startswith("t_spring"):                     # the springs stretch as the body rises
        S = np.eye(4); S[1, 1] = (12+q["lift"])/12.1; y0 = -60+10; return M @ T(0, y0, 0) @ S @ T(0, -y0, 0)
    return M
_pin = {}
def pin_axis(k):
    if k not in _pin:
        V = CACHE[k]["V"]; _pin[k] = ((V[:, 0].min()+V[:, 0].max())/2, 0, (V[:, 2].min()+V[:, 2].max())/2)
    return _pin[k]

# ---------------------------------------------------------------- meshes made here: threads, tools, stock
def grid_mesh(P, closed):
    """quads of a grid of points P[i, j, 3]; closed: joined in the first index"""
    n, m = P.shape[:2]; I = np.arange(n if closed else n-1); K = (I+1) % n; j = np.arange(m-1)
    A, B, C_, D = ((x[:, None]*m+y[None, :]).ravel() for x, y in ((I, j), (K, j), (K, j+1), (I, j+1)))
    return P.reshape(-1, 3), np.concatenate([np.stack([A, B, C_], 1), np.stack([A, C_, D], 1)])
def join(*ms):
    V, T_, n = [], [], 0
    for v, t in ms: V.append(v); T_.append(t+n); n += len(v)
    return np.concatenate(V).astype(np.float32), np.concatenate(T_)
def revolve(zs, rs, n=96, r_of=None):
    """solid of revolution along z; r_of(theta_deg, z, r) may change the radius (threads, flutes)"""
    th = np.linspace(0, 360, n, endpoint=False); Z_ = np.asarray(zs, float); R_ = np.broadcast_to(np.asarray(rs, float), (n, len(Z_))).copy()
    if r_of is not None: R_ = r_of(th[:, None], Z_[None, :], R_)
    c_, s_ = np.cos(np.radians(th))[:, None], np.sin(np.radians(th))[:, None]
    side = grid_mesh(np.stack([R_*c_, R_*s_, np.broadcast_to(Z_, R_.shape)], -1), True)
    caps = []
    for j, flip in ((0, True), (len(Z_)-1, False)):
        P = np.stack([np.stack([np.zeros(n), np.zeros(n), np.full(n, Z_[j])], -1), np.stack([R_[:, j]*c_[:, 0], R_[:, j]*s_[:, 0], np.full(n, Z_[j])], -1)], 1)
        v, t = grid_mesh(P, True); caps.append((v, t if flip else t[:, ::-1]))
    v, t = side; return join((v, t), *caps)
def trap(u, p_, h):
    """depth below the crest of a 30 degree trapezoidal thread at the distance u (mm) from the middle of a crest"""
    u = np.abs((u+p_/2) % p_-p_/2); return np.clip((u-0.183*p_)/math.tan(math.radians(15)), 0, h)
def helix_rows(z0, z1, p_, lead, h, phase):
    """heights at angle 0 of grid rows that follow the thread's edges, covering z0..z1 at every angle"""
    w = 0.183*p_; f = w+h*math.tan(math.radians(15)); k = np.arange(math.floor((z0-lead-phase)/p_)-1, math.ceil((z1+lead-phase)/p_)+2)
    return (phase+k[:, None]*p_+np.array([-f, -w, w, f])[None, :]).ravel()
def helix_grid(z0, z1, lead, rows, r_at, th):
    """surface between z0 and z1 whose rows climb with the thread; r_at(theta, z) gives the radius"""
    t_ = np.asarray(th)[:, None]; Z_ = np.clip(rows[None, :]+lead*t_/360, z0, z1); R_ = r_at(t_, Z_)
    return grid_mesh(np.stack([R_*np.cos(np.radians(t_)), R_*np.sin(np.radians(t_)), Z_], -1), False)
def screw_mesh(segs, zone, d, p_, h, starts=1, n=72):
    """turned shaft with a right-hand thread d x p_ (axial pitch), lead = starts*p_, over zone = (z0, z1)"""
    lead = starts*p_; out = []; z = 0.0
    for dia, l in segs:
        for u, v in ((z, max(z, min(zone[0], z+l))), (min(z+l, max(zone[1], z)), z+l)) if z < zone[1] and z+l > zone[0] else ((z, z+l),):
            if v-u > 1e-3: out.append(revolve([u, v], [dia/2, dia/2], n))
        z += l
    out.append(helix_grid(zone[0], zone[1], lead, helix_rows(*zone, p_, lead, h, 0.0), lambda t_, Z_: d/2-trap(Z_-lead*t_/360, p_, h), np.linspace(0, 360, n+1)))
    for zz, fl in ((zone[0], 1), (zone[1], 0)):
        t_ = np.linspace(0, 360, n+1); R_ = d/2-trap(zz-lead*t_/360, p_, h); c_, s_ = np.cos(np.radians(t_)), np.sin(np.radians(t_))
        v, t = grid_mesh(np.stack([np.stack([0*c_, 0*c_, 0*c_+zz], -1), np.stack([R_*c_, R_*s_, 0*c_+zz], -1)], 1), False); out.append((v, t if fl else t[:, ::-1]))
    return join(*out)
def box_mesh(pts_bot, pts_top):
    """prism between two equal polygons (lists of 3D points, counter-clockwise from outside the top)"""
    B, T_ = np.array(pts_bot, float), np.array(pts_top, float); n = len(B); t = []
    for i in range(n): k = (i+1) % n; t += [(i, k, n+k), (i, n+k, n+i)]
    for i in range(1, n-1): t += [(0, i+1, i), (n, n+i, n+i+1)]
    return np.concatenate([B, T_]).astype(np.float32), np.array(t)
def move(m, M): v, t = m; return (np.c_[v, np.ones(len(v))] @ M.T)[:, :3].astype(np.float32), t

def extra_meshes():
    E = {}
    flip = Rot(0, 180, (0, 0, 0))                    # lead_screw.py frame -> lathe frame, as view.py --true-thread
    E["LEAD"] = move(screw_mesh([(15, 60), (20, 520), (15, 60)], (60, 580), 20, 4, 2.25), T(0, -160, -43) @ flip)
    for t, L, scr, tip in (("s", 206, SCREW_S, 204), ("a", 234, SCREW["a"], 302), ("b", 234, SCREW["b"], 302)):
        E["SCR_"+t] = move(screw_mesh([(8, 8), (12, L-36), (24, 28)], (8, L-28), 12, 3, 1.6, n=48), T(*scr, tip))
    a_ = Rot(1, -90, (0, 0, 0))                      # stepper worm: 3 starts, axial pitch pi*1.5, od 24.4 (DRIVES.md, step 71)
    E["WORM3"] = move(screw_mesh([(18.2, 30)], (0, 30), 24.4, math.pi*1.5, 3.0, 3, 72), T(75, WY, 36) @ a_ @ T(0, 0, 60))
    # tools, in the frame of the reference build (turret at c 0, zc -330, station 0); each stands in its holder and turns with the turret
    tx, tz = REF["c"]+66, REF["zc"]+27; st = lambda ang: T(tx, -60+0.1, tz) @ Rot(1, ang, (0, 0, 0))
    X0, Y0 = -56.0, 60.0                             # turning bit, nose ground at the corner (x -56, z 63)
    top = [(X0, Y0, 63), (X0+1.2, Y0, 50), (X0+0.05, Y0, 46), (X0+.05, Y0, 8), (X0+10, Y0, 8), (X0+10, Y0, 59.5)]
    bot = [(x+(1.4 if z > 46.5 else 0), Y0-10, z-(1.6 if z > 55 else 0)) for x, _, z in top]
    E["TOOL_bit"] = move(box_mesh(bot[::-1], top[::-1]), st(0))
    bl = lambda x, y, z, dx, dy, dz: box_mesh([(x, y, z), (x+dx, y, z), (x+dx, y, z+dz), (x, y, z+dz)], [(x, y+dy, z), (x+dx, y+dy, z), (x+dx, y+dy, z+dz), (x, y+dy, z+dz)])
    E["TOOL_blade"] = move(bl(-60-BLADE, 44, 30, BLADE+18, 16, 3), st(180))
    at3 = st(270) @ T(-53, 60, 0)
    def flute(th, Z_, R_):                           # two twist flutes
        u = (th-360*Z_/60) % 180; g = np.clip(1-np.abs(u-45)/38, 0, 1); return np.where(Z_ > 46, np.minimum(R_, 7.5*(1-0.55*np.sqrt(g))), R_)
    zd = np.concatenate([[-25, 40-1e-3, 40, 46], np.arange(46.5, 40+OV-4.5, 1.0), np.linspace(40+OV-4.5, 40+OV, 8)])
    rd = np.where(zd < 40, 8, np.minimum(7.5, (40+OV-zd)*math.tan(math.radians(59))+1e-3))
    E["TOOL_drill"] = move(revolve(zd, rd, 72, flute), at3)
    bar = revolve([-25, 40-1e-3, 40, 40+OV+2], [8, 8, 4.5, 4.5], 48); z1 = 40+OV                 # bar d9 in front of the holder, cutting edge at z1, radius 8 toward +x of the lathe
    E["TOOL_bore"] = move(join(bar, bl(2, -3, z1-4, 6, 3, 4)), at3)
    w0, w1 = 0.183*LEAD, 0.183*LEAD+2.1*math.tan(math.radians(15))
    tip = [(2, 0, z1-1.45), (R_MINOR-2.1, 0, z1-w1), (R_MINOR, 0, z1-w0), (R_MINOR, 0, z1+w0), (R_MINOR-2.1, 0, z1+w1), (2, 0, z1+1.45)]
    E["TOOL_thread"] = move(join(revolve([-25, 40-1e-3, 40, 40+OV+2.5], [8, 8, 4.5, 4.5], 48), box_mesh([(x, -3, z) for x, _, z in tip], tip)), at3)
    return E

def stock_meshes(f, sec):
    """list of (surface mesh, section-face mesh or None, is the cut-off part).  sec: (from, to) world angles removed, or None"""
    ro, ri, td = f["ro"], f["ri"], f["td"]; solid = ro > np.maximum(ri+td, 0.02)+0.02
    idx = np.flatnonzero(np.diff(np.r_[0, solid.astype(int), 0])); out = []
    for i0, i1 in zip(idx[::2], idx[1::2]-1):
        if i1-i0 < 2: continue
        s_ = slice(i0, i1+1); z, o, n_, d = GZ[s_], ro[s_], ri[s_], td[s_]
        # keep only the samples where a profile bends, and every second one in the thread
        keep = np.zeros(len(z), bool); keep[[0, -1]] = True
        for y in (o, n_, d): dd = np.abs(np.diff(y, 2)) > 1e-4; keep[1:-1] |= dd
        z, o, n_, d = z[keep], o[keep], n_[keep], d[keep]
        full = sec is None; th = np.linspace(0, 360, 121) if full else np.linspace(sec[1], sec[0]+360, 97)
        t_, Z_ = th[:, None], z[None, :]; c_, s__ = np.cos(np.radians(t_)), np.sin(np.radians(t_))
        mid0 = LEAD*(-f["th"]/360)+f["z0"]                                  # height of a groove's middle at angle 0
        def groove(t__, zz, dd): u = zz-LEAD*t__/360-mid0; return np.clip(dd-np.maximum(0, np.abs((u+LEAD/2) % LEAD-LEAD/2)-0.183*LEAD)/math.tan(math.radians(15)), 0, None)
        pt = lambda R_: np.stack([R_*c_, R_*s__, np.broadcast_to(Z_, R_.shape)], -1)
        Ro = np.broadcast_to(o[None, :], (len(th), len(z))); Po = pt(Ro); inner = []
        j = 0
        while j < len(z)-1:                                                 # runs of equal thread depth
            m = j+1
            while m < len(z)-1 and abs(d[m]-d[j+1]) < 1e-4 and (d[j+1] == 0 or abs(n_[m]-n_[j+1]) < 1e-4): m += 1
            if d[j+1] > 0 and d[j] > 0 or (d[j+1] > 0 and j == 0):
                dd, rb = float(d[j+1]), float(n_[j+1]); inner.append(helix_grid(z[j], z[m], LEAD, helix_rows(z[j], z[m], LEAD, LEAD, dd, mid0), lambda q_, zz: rb+groove(q_, zz, dd), th))
                nx = float(d[min(m+1, len(z)-1)]); g1 = rb+groove(th[:, None], z[m], dd); g0 = rb+groove(th[:, None], z[m], nx)     # the step where a deeper pass has got to
                inner.append(grid_mesh(np.stack([np.concatenate([g*c_, g*s__, 0*g+z[m]], 1) for g in (g1, g0)], 1), False))
            else: inner.append(grid_mesh(pt(np.broadcast_to(n_[None, :], Ro.shape))[:, j:m+1], False))
            j = m
        vo, to = grid_mesh(Po, False); Pi = pt(np.broadcast_to(n_[None, :], Ro.shape)+0.0)
        for e_ in (0, -1):
            if d[e_] > 0: Pi[:, e_] = np.concatenate([(n_[e_]+groove(t_, z[e_], d[e_]))*c_, (n_[e_]+groove(t_, z[e_], d[e_]))*s__, 0*t_+z[e_]], 1)
        e0 = grid_mesh(np.stack([Pi[:, 0], Po[:, 0]], 1), False); e1 = grid_mesh(np.stack([Po[:, -1], Pi[:, -1]], 1), False)
        surf = join((vo, to), *[(v, t[:, ::-1]) for v, t in inner], e0, e1)
        cap = None
        if not full:
            zz = np.unique(np.r_[z, np.arange(z[0], z[-1], 0.1)]); oo, nn, dd_ = (np.interp(zz, GZ[s_], y[s_]) for y in (ro, ri, td)); faces = []
            for an in (th[0], th[-1]):                                      # the cut faces, with the thread's outline
                ca, sa = math.cos(math.radians(an)), math.sin(math.radians(an)); ri_ = nn+np.where(dd_ > 0, groove(an, zz, dd_), 0)
                faces.append(grid_mesh(np.stack([np.stack([x*ca, x*sa, zz], -1) for x in (ri_, oo)]), False))
            cap = join(*faces)
        out.append((surf, cap, z[-1] < ZF+0.05, join((vo, to), e0, e1)))
    return out

# ---------------------------------------------------------------- check against the part builders
def check():
    """move the cached parts to two other states and compare every bounding box with the parts built there"""
    worst = 0; bad = []
    for (zc, c, nut, r, station, drive, ga, gb, sel) in ((-241, -12, True, R_SHUT, 3, "T", 0, 0, 1), (-162, 30, False, 38, 2, "N", 0, 1, 0)):
        real = build_all(zc, c, nut, r, station, drive, ga, gb, sel)
        q = Sim().q; q.update(zc=zc, c=c, nut=float(nut), r=r, tau={0: 0, 3: 90, 2: 180}[station], crank={"T": 0, "N": 90, "S": 180}[drive], a=14.0*ga, b=14.0*gb, s=22.0*sel)
        q["d2"] = mesh_turn(0, *PAIR["a"][0][ga], S1, S2)-mesh_turn(0, 54, 72, S1, S2); q["d3"] = mesh_turn(0, *PAIR["b"][0][gb], S2, S3)-mesh_turn(0, 32, 64, S2, S3)
        n = 0
        for k, w in real.items():
            if k not in CACHE or not w.solids().vals(): continue
            V = (np.c_[CACHE[k]["V"], np.ones(len(CACHE[k]["V"]))] @ pose(k, q, CACHE[k]).T)[:, :3]
            b = w.val().BoundingBox(); d = max(abs(V.min(0)-(b.xmin, b.ymin, b.zmin)).max(), abs(V.max(0)-(b.xmax, b.ymax, b.zmax)).max()); n += 1
            if d > 0.6: bad.append((k, round(float(d), 2), station))
            else: worst = max(worst, d)
        print(f"state zc {zc} c {c} station {station} drive {drive} gears {ga}{gb}{sel}: {n} parts compared")
    print("largest box difference among the matching parts:", round(float(worst), 2), "mm; not matching:", bad)

def check_motion(s):
    """no part may jump, gears must stay in mesh, and the saddle must follow the screw"""
    for i, (f, g) in enumerate(zip(s.frames, s.frames[1:])):
        if f["shot"] != g["shot"] and not s.shots[g["shot"]].get("cont"): continue
        if f["nut"] == 0 == g["nut"]: assert abs((g["zc"]-f["zc"])+LEAD*(g["L"]-f["L"])/360) < 1e-6, i
    mm = {}
    for i, f in enumerate(s.frames):
        ang = {"s": (f["psi"], s.Ts+f["th"]), "a": (f["th"], s.Ta+f["d2"]), "b": (f["d2"], s.Tb+f["d3"])}
        for t, wd in (("s", 20), ("a", 12), ("b", 12)):
            step = PAIR[t][3]
            for k in range(len(PAIR[t][0])):
                if abs(f[t]-k*step) < wd: mm[t] = max(mm.get(t, 0), abs(misfit(t, k, *ang[t])))
    print("worst misfit of any pair of teeth that is in mesh, in tooth pitches:", {k: round(v, 3) for k, v in mm.items()})
    assert len(stock_meshes(s.frames[-1], None)) == 2, "the nut was not parted off"
    f = s.frames[-1]; part = GZ < ZF-0.05; mid = (GZ > ZB+2) & part
    z = GZ[part]; ro, ri, td = f["ro"][part], f["ri"][part], f["td"][part]; ok = ro > 0.1
    print(f"finished nut: length {z[ok].max()-z[ok].min():.1f}, body d {2*ro[ok][5]:.1f}, flange d {2*ro[-5]:.1f}, flange {(ro > 25).sum()*0.1:.1f} thick, bore d {2*ri[mid[part]].min():.1f}, thread to d {2*(ri+td)[mid[part]].max():.1f}   (parts/lift_nut.py: 60, 40, 60, 12, thread Tr20x4)")

# ---------------------------------------------------------------- drawing
def scene():
    import vtkmodules.vtkRenderingOpenGL2, vtkmodules.vtkInteractionStyle    # noqa
    from vtkmodules.vtkCommonCore import vtkPoints
    from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray
    from vtkmodules.vtkCommonMath import vtkMatrix4x4
    from vtkmodules.vtkFiltersCore import vtkPolyDataNormals, vtkFeatureEdges, vtkCleanPolyData
    from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow, vtkWindowToImageFilter, vtkLight
    from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy
    from PIL import Image, ImageDraw, ImageFont
    def raw(m):
        V, T_ = m; pts = vtkPoints(); pts.SetData(numpy_to_vtk(np.ascontiguousarray(V, np.float32), deep=1))
        ca = vtkCellArray(); ca.SetData(numpy_to_vtkIdTypeArray(np.arange(0, 3*len(T_)+1, 3, dtype=np.int64), deep=1), numpy_to_vtkIdTypeArray(np.ascontiguousarray(T_, np.int64).ravel(), deep=1))
        d = vtkPolyData(); d.SetPoints(pts); d.SetPolys(ca); return d
    def smooth(d, ang=30):
        n = vtkPolyDataNormals(); n.SetInputData(d); n.SetFeatureAngle(ang); n.SplittingOn(); n.ConsistencyOff(); n.Update(); return n.GetOutput()
    def actor(d, rgb, metal=True):
        mp = vtkPolyDataMapper(); mp.SetInputData(d); mp.ScalarVisibilityOff(); mp.SetResolveCoincidentTopologyToPolygonOffset(); x = vtkActor(); x.SetMapper(mp); pr = x.GetProperty(); pr.SetColor(*rgb)
        pr.SetAmbient(0.22); pr.SetDiffuse(0.78); pr.SetSpecular(0.35 if metal else 0.1); pr.SetSpecularPower(28); return x
    def edges(d):
        cl = vtkCleanPolyData(); cl.SetInputData(d); cl.Update()
        fe = vtkFeatureEdges(); fe.SetInputData(cl.GetOutput()); fe.SetFeatureAngle(32); fe.BoundaryEdgesOff(); fe.NonManifoldEdgesOff(); fe.ManifoldEdgesOff(); fe.ColoringOff(); fe.Update()
        x = actor(fe.GetOutput(), (0.10, 0.11, 0.13), False); x.GetProperty().LightingOff(); x.GetProperty().SetLineWidth(1.3*U); x.GetProperty().SetOpacity(1); return x
    def setm(x, M):
        m = vtkMatrix4x4(); m.DeepCopy(np.ascontiguousarray(M, float).ravel().tolist()); x.SetUserMatrix(m)
    ren = vtkRenderer(); ren.SetBackground(0.965, 0.962, 0.95); ren.SetBackground2(0.80, 0.84, 0.89); ren.GradientBackgroundOn()
    ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(6); ren.SetOcclusionRatio(0.02); ren.AutomaticLightCreationOff(); ren.TwoSidedLightingOn()
    for pos, inten in (((-0.5, 0.9, 1.0), 0.78), ((1.0, 0.25, 0.7), 0.36), ((0.1, -0.8, 0.6), 0.18)):
        l = vtkLight(); l.SetLightTypeToCameraLight(); l.SetPosition(*pos); l.SetFocalPoint(0, 0, 0); l.SetIntensity(inten); ren.AddLight(l)
    win = vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetAlphaBitPlanes(1); win.SetMultiSamples(0); win.AddRenderer(ren); win.SetSize(W, H)
    ren.UseFXAAOn()
    vtkPolyDataMapper.SetResolveCoincidentTopologyPolygonOffsetParameters(0.0, 0.0); vtkPolyDataMapper.SetResolveCoincidentTopologyLineOffsetParameters(0.0, -0.05)     # more, and hidden edges show through
    GRAY, DARK, STEEL, BLUE, GOLD, ORANGE, RED, GREEN, BRASS, BELT = (.66, .69, .73), (.42, .45, .50), (.80, .82, .85), (.36, .55, .78), (.90, .72, .30), (.93, .55, .20), (.80, .27, .22), (.38, .62, .45), (.80, .58, .28), (.45, .33, .24)
    def colour(k):
        if k in ("ring", "nut_cam", "dog_collar") or k.endswith("_fork"): return ORANGE
        if k.startswith("jaw") or k in ("half_p", "half_n", "drive_sleeve", "a_cluster", "b_cluster", "sd_cluster", "t_ring"): return BLUE
        if k in ("g_spindle", "g_input", "g_idler", "dog_hub", "t_ipinion", "t_cpinion", "t_nut", "hn_pinion", "pk_gear_big", "pk_gear_small") or k.startswith(("a0_", "a1_", "a2_", "b0_", "b1_", "sd_drive")): return GOLD
        if k in ("worm", "crank", "WORM3") or k.startswith("SCR_") or k in ("K_key_key",): return RED
        if k.startswith("TOOL"): return (.25, .27, .31)
        if "belt" in k: return BELT
        if k.endswith("_module") or k in ("motor",): return GREEN
        if "holder" in k: return (.55, .60, .68)
        if k in ("t_body", "t_base"): return (.60, .66, .74)
        if k.startswith(("pin", "K_")): return DARK
        if "shaft" in k or k in ("spindle", "LEAD", "jackshaft", "hn_rod", "coupling"): return STEEL
        return GRAY
    skip = {"lead_screw", "bit", "sh_a_screw", "sh_b_screw", "sh_s_screw"}
    A = {}
    for k, o in {**{k: (v["V"], v["T"]) for k, v in CACHE.items() if k not in skip}, **extra_meshes()}.items():
        d = raw(o); x = actor(smooth(d), colour(k)); e_ = edges(d) if k not in ("LEAD", "SCR_a", "SCR_b", "SCR_s", "WORM3", "TOOL_drill", "worm") else None
        ren.AddActor(x); A[k] = (x, e_)
        if e_: ren.AddActor(e_)
    for n, (dx, w) in {"LACE_f": (5, 68), "LACE_m": (4, 32)}.items():
        x = actor(raw(move(box_mesh([(-4, -.4, 0), (4, -.4, 0), (4, -.4, w), (-4, -.4, w)], [(-4, dx+.6, 0), (4, dx+.6, 0), (4, dx+.6, w), (-4, dx+.6, w)]), np.eye(4))), (.93, .88, .75), False); ren.AddActor(x); A[n] = (x, None)
    GHOSTP = {}
    def lace(k, q):
        """position of a belt's lacing: runs round the belt path with the belt"""
        if k == "LACE_f": P, Q, r1, r2, s0, z = (0, 0), J, 50.05, 50.05, math.radians(q["th"])*50.05, 125
        else: P, Q, r1, r2, s0, z = C, MOTOR, 112.5, 22.5, math.radians(q["psi"])*112.5, 364
        L = math.dist(P, Q); b = math.atan2(Q[1]-P[1], Q[0]-P[0]); g = math.acos((r1-r2)/L); run_ = L*math.sin(g); arc1, arc2 = r1*(2*math.pi-2*g), r2*2*g
        s_ = (s0+60) % (2*run_+arc1+arc2)                     # counter-clockwise, starting where the belt arrives on the first pulley
        if s_ < arc1: an = b+g+s_/r1; pt, no = P, an; x, y = P[0]+r1*math.cos(an), P[1]+r1*math.sin(an)
        elif s_ < arc1+run_: u = (s_-arc1)/run_; no = b-g; x, y = (P[i]+(r1+(r2-r1)*u)*f(no)+(Q[i]-P[i])*u for i, f in ((0, math.cos), (1, math.sin)))
        elif s_ < arc1+run_+arc2: no = b-g+(s_-arc1-run_)/r2; x, y = Q[0]+r2*math.cos(no), Q[1]+r2*math.sin(no)
        else: u = (s_-arc1-run_-arc2)/run_; no = b+g; x, y = (Q[i]+(r2+(r1-r2)*u)*f(no)+(P[i]-Q[i])*u for i, f in ((0, math.cos), (1, math.sin)))
        return T(x, y, z) @ Rot(2, math.degrees(no)-90, (0, 0, 0))
    font = lambda sz, b=False: next((ImageFont.truetype(n, round(sz*U)) for n in ((("LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf") if b else ("LiberationSans-Regular.ttf", "DejaVuSans.ttf"))) if _has(ImageFont, n)), ImageFont.load_default(round(sz*U)))
    F1, F2, F3, F4 = font(38, True), font(25), font(23, True), font(22)
    stock_ac = []
    def draw(i, s, path):
        f = s.frames[i]; sh = s.shots[f["shot"]]; v = sh["view"]; first = f["shot"]
        while s.shots[first].get("cont"): first -= 1
        last = f["shot"]+1
        while last < len(s.shots) and s.shots[last].get("cont"): last += 1
        i0 = s.shots[first]["start"]; i1 = s.shots[last]["start"] if last < len(s.shots) else len(s.frames)
        t = (i-i0)/max(1, i1-i0-1); e_ = t*t*(3-2*t)
        hide, ghost, only = v.get("hide", ()), v.get("ghost", ()), v.get("only"); only_ = None if only is None else tuple(only)
        tool = {"drill": "TOOL_drill", "bore": "TOOL_bore", "thread": "TOOL_thread"}[f["tool3"]]
        for k, (x, ed) in A.items():
            vis = not v.get("beauty") and (k.startswith(only_) if only_ else not k.startswith(hide) if hide else True)
            if k.startswith("TOOL_") and k in ("TOOL_drill", "TOOL_bore", "TOOL_thread") and k != tool: vis = False
            x.SetVisibility(vis); g = vis and bool(ghost) and k.startswith(tuple(ghost)) and k not in ("bore",)
            x.GetProperty().SetOpacity(0.16 if g else 1.0)
            if ed: ed.SetVisibility(vis); ed.GetProperty().SetOpacity(0.35 if g else 1.0)
            if not vis: continue
            M = lace(k, f) if k.startswith("LACE") else pose(k, f, CACHE.get(k) or (TOOLINFO if k.startswith("TOOL") else None))
            setm(x, M)
            if ed: setm(ed, M)
        for x in stock_ac: ren.RemoveActor(x)
        stock_ac.clear()
        if not only or v.get("beauty"):
            sec = (25, 150) if v.get("section") else None
            if v.get("beauty") and t > 0.3: w_ = 52*min(1, (t-0.3)/0.22); sec = (160-w_, 160+w_)
            fr = f
            for surf, cap, cutoff, outer in stock_meshes(fr, sec):
                if (v.get("beauty") and not cutoff) or (v.get("nopart") and cutoff): continue
                M = np.eye(4)
                if cutoff and not v.get("beauty") and f["part"] > 0: M = T(0, -150*f["part"]**2, -26*f["part"]) @ Rot(0, -25*f["part"], (0, 0, -135))
                d = raw(surf)
                for dd, col, al in ((smooth(d, 25), (.84, .58, .26), 1), *(((raw(cap), (.97, .80, .50), 1),) if cap else ())):
                    x = actor(dd, col); setm(x, M); ren.AddActor(x); stock_ac.append(x)
                    if v.get("stock_alpha"): x.GetProperty().SetOpacity(v["stock_alpha"])
                    if col[0] > .9: x.GetProperty().SetAmbient(.5); x.GetProperty().SetDiffuse(.5); x.GetProperty().SetSpecular(0)
                ed = edges(raw(outer)); setm(ed, M); ed.GetProperty().SetOpacity(.55); ren.AddActor(ed); stock_ac.append(ed)
        (p0, c0, a0), (p1, c1, a1) = s.shots[first]["cam"]; L_ = lambda u, w_: np.array(u, float)*(1-e_)+np.array(w_, float)*e_
        pos, foc = L_(p0, p1), L_(c0, c1); ang = a0+(a1-a0)*e_
        # the captions cover the bottom: look a little lower so that the subject sits in the clear part
        cam = ren.GetActiveCamera(); cam.SetPosition(*pos); cam.SetFocalPoint(*foc); cam.SetViewUp(0, 1, 0); cam.SetViewAngle(ang); cam.SetWindowCenter(0, -0.10); ren.ResetCameraClippingRange(); win.Render()
        wf = vtkWindowToImageFilter(); wf.SetInput(win); wf.ReadFrontBufferOff(); wf.Update(); o = wf.GetOutput(); dx, dy, _ = o.GetDimensions()
        im = Image.fromarray(vtk_to_numpy(o.GetPointData().GetScalars()).reshape(dy, dx, 3)[::-1]).convert("RGB")
        d_ = ImageDraw.Draw(im, "RGBA")
        for name, fn, off in (v.get("labels", ()) if t >= v.get("label_from", 0) and (i-i0) < v.get("until", 1e9) else ()):
            ren.SetWorldPoint(*fn(f), 1); ren.WorldToDisplay(); sx, sy, _ = ren.GetDisplayPoint(); sy = H-sy; tx, ty = sx+off[0]*U, sy+off[1]*U
            tw = d_.textlength(name, font=F3); tx = min(max(tx, 20*U+tw/2), W-20*U-tw/2); ty = min(max(ty, 30*U), 890*U)
            d_.line((sx, sy, tx, ty), fill=(20, 22, 26, 230), width=max(1, round(2*U))); d_.ellipse((sx-5*U, sy-5*U, sx+5*U, sy+5*U), fill=(20, 22, 26, 255))
            d_.rounded_rectangle((tx-tw/2-10*U, ty-17*U, tx+tw/2+10*U, ty+17*U), 6*U, fill=(255, 255, 255, 235), outline=(20, 22, 26, 255), width=1); d_.text((tx, ty), name, font=F3, fill=(15, 17, 20), anchor="mm")
        d_.rectangle((0, 944*U, W, H), fill=(22, 26, 33, 238)); d_.text((40*U, 989*U), sh["cap"], font=F1, fill=(255, 255, 255), anchor="lm"); d_.text((40*U, 1040*U), sh["sub"], font=F2, fill=(205, 212, 222), anchor="lm")
        if not v.get("beauty"):
            (b1, b2), pit = PAIR["s"][0][round(f["s"]/22)], 4*(PAIR["a"][0][round(f["a"]/14)][0]/PAIR["a"][0][round(f["a"]/14)][1])*(PAIR["b"][0][round(f["b"]/14)][0]/PAIR["b"][0][round(f["b"]/14)][1])
            mv = lambda t_: abs(f[t_]/PAIR[t_][3]-round(f[t_]/PAIR[t_][3])) > 1e-3
            rows = (("Spindle", ("stopped" if abs(f["w"]) < 1e-6 else "jogging" if abs(f["w"]) < 1.2 else "reversing" if f["w"] > 0 else "turning")+(", shifting" if mv("s") else f", gears {b1}:{b2}")),
                    ("Lead screw", {0: "driven by the gear train", 90: "free", 180: "driven by the stepper"}.get(round(f["crank"]), "changing drive")), ("Thread gears", "shifting" if mv("a") or mv("b") else f"{pit:g} mm pitch"))
            d_.rounded_rectangle((W-470*U, 24*U, W-24*U, 138*U), 8*U, fill=(255, 255, 255, 215), outline=(150, 155, 162, 255))
            for r_, (u, w_) in enumerate(rows): d_.text((W-452*U, (48+33*r_)*U), u, font=F4, fill=(90, 96, 104), anchor="lm"); d_.text((W-300*U, (48+33*r_)*U), w_, font=F4, fill=(15, 17, 20), anchor="lm")
        im.save(path, compress_level=1)
    return draw
def _has(IF, n):
    try: IF.truetype(n, 10); return True
    except OSError: return False
TOOLINFO = dict(dz=np.array([0, 0, 1.0]), dc=np.array([1.0, 0, 0]))

def worker(todo, s):
    draw = scene()
    for n, i in enumerate(todo):
        draw(i, s, os.path.join(a.out, f"f{i:05d}.png"))
        if n % 100 == 0: print("frame", i, "of", len(s.frames)); sys.stdout.flush()

if __name__ == "__main__":
    s = program()
    if a.list:
        for x in s.shots: print(f"{x['start']/a.fps:6.1f} s  frame {x['start']:5d}  {x['name']:8s} {x['cap']}")
        print(f"{len(s.frames)/a.fps:6.1f} s  {len(s.frames)} frames"); check_motion(s); sys.exit()
    cf = os.path.join(a.out, "lathe_cache.pkl")
    if os.path.exists(cf) and not a.rebuild: CACHE = pickle.load(open(cf, "rb"))
    else: CACHE = build_cache(); pickle.dump(CACHE, open(cf, "wb"))
    if a.check: check_motion(s); check(); sys.exit()
    todo = sorted(int(v) for v in a.frames.split(",")) if a.frames else list(range(len(s.frames)))
    if not a.frames:
        for n in os.listdir(a.out):
            if re.fullmatch(r"f\d{5}\.png", n): os.remove(os.path.join(a.out, n))
    jobs = max(1, min(a.jobs or 1, len(todo)))
    if jobs == 1: worker(todo, s)
    else:                                       # interleaved blocks, so that the processes finish together
        ps = [multiprocessing.get_context("fork").Process(target=worker, args=(todo[k::jobs], s)) for k in range(jobs)]
        [x.start() for x in ps]; [x.join() for x in ps]
        if any(x.exitcode for x in ps): sys.exit("a drawing process failed")
    if a.video:
        if a.frames: sys.exit("--video needs all the pictures: leave out --frames")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", os.path.join(a.out, "f%05d.png"), "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                        *(["-c:v", "libvpx-vp9", "-crf", "38", "-b:v", "0", "-row-mt", "1", "-cpu-used", "3", "-pix_fmt", "yuv420p"] if a.video.endswith(".webm") else ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p"]), a.video], check=True)
        print("wrote", a.video)
