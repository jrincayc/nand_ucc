#!/usr/bin/env python3
"""Animation of the arm loading a bar into the chuck, the lathe turning it, and the arm taking it away (README step 116).

  python animate.py --frames 0,60,120 --out /tmp/anim          a few pictures (the first run builds a cache, about 3 to 4 minutes)
  python animate.py --out /tmp/anim --video /tmp/anim/turn.mp4  every frame and the video (needs ffmpeg)

Method.  Parts are built and tessellated once (cache file anim_cache.pkl next to --out); each frame only moves them with
transform matrices.  The motion of each part with the saddle (zc, c), the arm lift and the boom extension is found by
finite differences of the real part builders (all of these are pure translations; a part that changes shape is listed and
drawn in its first position).  The wrist roll and the gripper opening are fixed per picture, so the tool is built for
each of them once.  The turned stock is revolved from the cutting path every frame.
Shown: the lathe with the thread gearbox, spindle drive, half-nut rod, conductor bars and shoes and the selector (as `view.py --gearbox --drive --power`). Not shown: the tailstock and steady, the conductor wires, the tool stands.
The path is checked: `--exact 2` runs an OpenCascade clash test of the moving arm, tool, gripped bar or part and the chuck-held bar or part against the lathe and stations at every 2nd arm frame (255 frames, about 10 minutes); the last run (README step 119) found no clash, including the pick-up from the station vees, the load, the unload and the put-down. A clash lasting less than 2 frames could be missed. The frames with the saddle cutting are left out there (the arm is parked then); `--cut 8` tests the carriage, turret and bar in those (README step 128). The gripper has the bar pad jaws and takes the d95 bar straight from the station vees at its centre, closes on the d70 turned part at the same place, and puts the part into the output station (turntable the long way round, to -270).
"""
import argparse, math, os, pickle, subprocess, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cadquery as cq

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--out", default="anim", help="directory for the pictures and the cache")
p.add_argument("--frames", help="comma list of frame numbers to draw (default all)")
p.add_argument("--video", metavar="FILE", help="make a video from all the pictures with ffmpeg")
p.add_argument("--fps", type=int, default=20)
p.add_argument("--size", default="960x540")
p.add_argument("--cam", default="-0.7,0.7,0.9", help="viewing direction from the scene centre, lathe x,y,z")
p.add_argument("--focus", default="330,0,-300", help="point looked at, lathe x,y,z")
p.add_argument("--dist", type=float, default=3300, help="camera distance")
p.add_argument("--check", type=int, metavar="STEP", help="screen every STEP-th frame for bounding-box contacts of the moving arm, cradle and stock with the lathe and stations, then stop")
p.add_argument("--exact", type=int, metavar="STEP", help="exact (OpenCascade) clash check of the moving arm, tool, cradle and bar against the lathe and stations every STEP-th arm frame, then stop")
p.add_argument("--cut", type=int, metavar="STEP", help="exact clash check of the carriage, turret and bar against the lathe in every STEP-th frame with the saddle away from its parking place, then stop")
p.add_argument("--rebuild", action="store_true", help="ignore the cache")
p.add_argument("--list", action="store_true", help="print the frame table and stop")
a = p.parse_args()
W, H = (int(v) for v in a.size.split("x"))
os.makedirs(a.out, exist_ok=True)

# ---------------------------------------------------------------- the motion script
BAR_D, BAR_ZC = 95.0, -242.0            # bar diameter, centre z (chuck_load.py used -228: its bar end, z -43, is 13 mm inside the jaws' inner step, which fills z -56..-42 at radius 25.5; the free outer step is only z -68..-56, so the bar end is put at z -57): free end at z -427
Z_END = BAR_ZC-185
TIP_DZ = 90.0                           # tool tip z = saddle zc + TIP_DZ ; tool tip radius = 10 + c   (nose of `bit` in lathe.turret(); it was -3, the back of turning_holder, until README step 128)
PASS_R = (43.0, 39.0, 35.0)             # cutting radii, three passes
C_CLEAR = 40.0
FEED = (-523.0, -260.0)                 # saddle zc at the start and end of a cut (tool tip z -433 to -170; the bar's free end is at z -427)
PARK_Z = -620.0
R_OPEN, R_SHUT = 50.0, 45.5            # jaw pin radius: open limit; closed on d95 (outer step face at R_p + 2 = bar radius, CHUCK.md)
PHI_O = -270.0                           # the output station (turntable +90) reached the long way round, so the wrist roll (tracking -180 - phi) goes from -12 to +90 and stays inside +-180
PHI_S, EXT_S = -84.35, 0.0              # arm over the input station (60 off the dock line, 610 away; README 123), boom in
J_OPEN, J_BAR, J_PART = 33.0, 0.0, -14.4   # gripper jaw opening s (README step 119): open; closed on the d95 bar (pad apex 54.85 from the axis); closed on the d70 turned part (apex 40.4, s = -14.435 exactly; 0.03 mm short)
PAD_PC, PAD_EDGE = 70.0, 39              # bar pad jaws: bar axis under the body bottom, `edge` argument of gripper() (leg face at 40 + s)

def ease(t): return 0.5-0.5*math.cos(math.pi*t)
def lerp(a_, b_, t): return a_+(b_-a_)*t

def solve_final(zc_bar=None):
    """turntable, boom extension, roll and lift that put the cradle with the bar at the chuck (same arithmetic as swing.pose for the gripper)."""
    import importlib, arm, gripper, stations
    m = lambda n: importlib.import_module("parts."+n)
    zc_bar = BAR_ZC if zc_bar is None else zc_bar
    xd, yd = -stations.DOCK[0], -(zc_bar-stations.DOCK[1])
    R = math.hypot(xd, yd); th = math.degrees(math.atan2(yd, xd)); ext = R-610
    roll = -th if abs(th) <= 90 else 180-th if th > 0 else -180-th
    d = 95; wk = gripper.work("long", d); zw = wk.val().BoundingBox().zmax-d/2          # bar axis above the station plate face, bar resting in the vees
    yb = PAD_PC                                                                        # body bottom above the bar axis
    z0 = m("seat_pad").make(*m("seat_pad").variants["dock"]).val().BoundingBox().zmax
    t0 = arm.tool(0, ext, roll, "barpad", 0, PAD_EDGE)
    zbot0 = t0["grip_body"].val().BoundingBox().zmin+z0+91.5+stations.DRUM
    lift = (yb-stations.DOCKY)-zbot0
    assert 0 <= lift <= arm.TRAVEL and 0 <= ext <= arm.EXT, (lift, ext)
    lift_pick = lift+(stations.BENCH+12+zw)                                            # the bar axis at the station (plate face at BENCH + 12) instead of at the chuck axis (y 0)
    return dict(phi=th, ext=ext, roll=roll, lift=lift, zw=zw, z0=z0, lift_pick=lift_pick)

LIFT_SWING = 450.0                       # lift while swinging over the headstock (arm travel is 500)

def script(F, Wp):
    """list of frames: dict(phi, ext, lift, jaws, zc, c, carry, bar, cut, active)
    carry: 'full' bar in the gripper, 'empty', 'part' finished part in the gripper; bar: 'carried' | 'chuck' | 'placed' (resting in the station vees)"""
    fr = []
    L = F["lift"]
    LP = F["lift_pick"]
    cur = dict(phi=PHI_S, ext=EXT_S, lift=LP, jaws=J_OPEN, zc=PARK_Z, c=0.0, r=R_OPEN)
    st = {}
    def add(n, **kw):
        nonlocal cur
        tgt = dict(cur, **{k: v for k, v in kw.items() if k in cur})
        lin = kw.get("lin", False)
        for i in range(n):
            t = (i+1)/n; t = t if lin else ease(t)
            d = {k: lerp(cur[k], tgt[k], t) for k in cur}
            d.update(st); d.setdefault("active", False); d["active"] = kw.get("active", False)
            fr.append(d)
        cur = tgt
    def hold(n):
        for _ in range(n):
            d = dict(cur); d.update(st); d["active"] = False; fr.append(d)
    def to_chuck():
        add(20, lift=LIFT_SWING)                                    # lift over the headstock
        add(45, phi=Wp["phi"], ext=Wp["ext"], lift=LIFT_SWING)      # swing to the point 70 mm back along the bar
        add(20, lift=Wp["lift"])                                    # down to the chuck axis height
        add(14, phi=F["phi"], ext=F["ext"], lift=F["lift"], lin=True)   # last 70 mm along the bar axis
        hold(4)
    def from_chuck(phi_to=PHI_S):
        add(14, phi=Wp["phi"], ext=Wp["ext"], lift=Wp["lift"], lin=True)    # back along the bar axis, jaws open or holding the part
        add(20, lift=LIFT_SWING)
        add(45 if phi_to == PHI_S else 70, phi=phi_to, ext=EXT_S, lift=LIFT_SWING)
    st.update(carry="full", bar="carried", cut=0)
    hold(8)
    add(10, jaws=J_BAR)                                             # the gripper closes on the d95 bar lying in the station vees
    to_chuck()
    add(10, r=R_SHUT)                                               # the chuck closes on the bar
    st.update(carry="empty", bar="chuck", cut=0)                    # the chuck holds the bar; the gripper opens
    add(8, jaws=J_OPEN)
    from_chuck()
    add(20, lift=L)
    for i, r in enumerate(PASS_R):
        c_cut = r-10.0
        n = st["cut"]
        add(10, zc=FEED[0], c=C_CLEAR)
        add(6, c=c_cut)
        st["cut"] = n+1
        add(32, zc=FEED[1], lin=True, active=True)
        add(6, c=C_CLEAR)
        add(14, zc=PARK_Z)
    add(6, c=0.0)
    to_chuck()
    hold(2)
    add(8, jaws=J_PART)                                             # the gripper closes on the turned d70 part (it needs jaw travel to s = -14.4, thread zone from 25)
    st.update(carry="part", bar="carried")                          # the part is in the gripper and the chuck opens
    add(10, r=R_OPEN)
    from_chuck(PHI_O)
    add(20, lift=LP)                                                # lowered into the output station's vees
    st.update(bar="placed")
    add(8, jaws=J_OPEN)
    add(20, lift=LIFT_SWING)
    hold(10)
    return fr

def stock_profile(cut, zc_now, active):
    """(z, r) steps of the stock after `cut` complete passes (index into PASS_R) plus the cut in progress"""
    prof = [(Z_END, BAR_D/2)]
    pts = []   # list of (z_end_of_cut, r)
    zlim = FEED[1]+TIP_DZ
    done = cut-1 if active else cut
    for i in range(done): pts.append((zlim, PASS_R[i]))
    if active: pts.append((min(max(zc_now+TIP_DZ, Z_END), zlim), PASS_R[cut-1]))
    return pts

def stock_solid(cut, zc_now, active, finished=False):
    r0 = BAR_D/2; zt = BAR_ZC+185
    pts = stock_profile(cut, zc_now, active)
    # radius as a function of z: min over the passes of r_i for z in [Z_END, z_i]
    zs = sorted({Z_END, zt}|{z for z, _ in pts})
    prof = []
    for z0, z1 in zip(zs[:-1], zs[1:]):
        zm = 0.5*(z0+z1)
        r = min([r0]+[ri for zi, ri in pts if zm <= zi])
        prof.append((z0, z1, r))
    poly = [(0, zs[0])]
    for z0, z1, r in prof:
        poly += [(r, z0), (r, z1)]
    poly.append((0, zs[-1]))
    pts2 = [poly[0]]
    for q in poly[1:]:
        if q != pts2[-1]: pts2.append(q)
    w = cq.Workplane("XZ").polyline(pts2).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return w

# ---------------------------------------------------------------- geometry, cache
def tess(wp, tol=0.6):
    V, T = [], []
    n = 0
    for s in wp.solids().vals():
        v, t = s.tessellate(tol, 0.35)
        V += [(q.x, q.y, q.z) for q in v]; T += [(i+n, j+n, k+n) for i, j, k in t]; n += len(v)
    return np.array(V, float).reshape(-1, 3), np.array(T, int).reshape(-1, 3)

def centre(wp):
    c = wp.val().Center(); return np.array([c.x, c.y, c.z])

def fd(build, base, steps):
    """meshes of build(**base) and per-unit translations of every part for each step parameter. Parts that change shape get None."""
    b0 = build(**base)
    out = {k: {"mesh": tess(p), "vol": p.val().Volume(), "c": centre(p), "d": {}} for k, p in b0.items()}
    for name, delta in steps.items():
        kw = dict(base); kw[name] = base[name]+delta
        b1 = build(**kw)
        for k, o in out.items():
            if k not in b1: o["d"][name] = None; continue
            q = b1[k]
            if abs(q.val().Volume()-o["vol"]) > 1e-6*max(1, o["vol"]):
                o["d"][name] = None
            else:
                o["d"][name] = (centre(q)-o["c"])/delta
    return out

def lathe_all(zc, c, r):
    """the lathe as `view.py --gearbox --drive --power` shows it: thread gearbox, spindle drive, half-nut rod, conductor bars and shoes, selector"""
    import lathe, gearbox, spindle_drive, halfnut, carriage_power
    out = dict(lathe.items(zc, c, False, r))
    out.update(gearbox.items()); out.update(spindle_drive.items())
    out.update(halfnut.items(zc, False)); out.update(carriage_power.fixed()); out.update(carriage_power.moving(zc))
    return out

def build_cache(F):
    import lathe, stations, arm
    print("building the lathe parts ..."); sys.stdout.flush()
    L = fd(lathe_all, dict(zc=PARK_Z, c=0.0, r=R_OPEN), dict(zc=100.0, c=40.0, r=-4.5))
    print("building the stations, car and dock ..."); sys.stdout.flush()
    S = {k: {"mesh": tess(p)} for k, p in stations.items(arm=False).items()}
    print("building the arm (three builds of about 30 s each) ..."); sys.stdout.flush()
    A = fd(lambda lift, ext: stations.arm_dock(0, lift, ext), dict(lift=0.0, ext=0.0), dict(lift=100.0, ext=100.0))
    print("building the tool ..."); sys.stdout.flush()
    T = {}
    z0 = F["z0"]
    for j in (J_PART, J_BAR, 16.0, J_OPEN):
        t = arm.tool(0, 0, F["roll"], "barpad", j, PAD_EDGE)
        T[j] = {k: {"mesh": tess(q.translate((0, 0, z0+91.5+stations.DRUM)))} for k, q in t.items()}
    bad = [(k, n) for D in (L, A) for k, o in D.items() for n, v in o["d"].items() if v is None]
    print("parts that change shape with the motion (drawn in the first position):", sorted({k for k, n in bad}))
    return dict(L=L, S=S, A=A, T=T, F=F)

cache_file = os.path.join(a.out, "anim_cache.pkl")
F = solve_final()
WP = solve_final(BAR_ZC-70.0)
print(f"approach point 70 mm back along the bar: turntable {WP['phi']:.1f}, ext {WP['ext']:.1f}, roll {WP['roll']:.1f}, lift {WP['lift']:.1f}")
print(f"arm at the chuck: turntable {F['phi']:.1f}, ext {F['ext']:.1f}, roll {F['roll']:.1f}, lift {F['lift']:.1f}")
frames = script(F, WP)
if a.list:
    for i, f in enumerate(frames): print(i, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in f.items()})
    sys.exit()
if os.path.exists(cache_file) and not a.rebuild:
    cache = pickle.load(open(cache_file, "rb"))
else:
    cache = build_cache(F)
    pickle.dump(cache, open(cache_file, "wb"))

# ---------------------------------------------------------------- transforms
import stations as _st
DOCK = (_st.DOCK[0], _st.DOCKY, _st.DOCK[1])
def Tm(x, y, z):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M
def Rz(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); M = np.eye(4); M[0, 0], M[0, 1], M[1, 0], M[1, 1] = c, -s, s, c; return M
RX = np.eye(4); RX[1, 1], RX[1, 2], RX[2, 1], RX[2, 2] = 0, 1, -1, 0          # rotate about x by -90 degrees: y' = z, z' = -y
TO_LATHE = Tm(*DOCK) @ RX
STAT = ("arm_base", "arm_slide", "arm_screw", "arm_deck", "arm_ring", "arm_pin", "pin", "pin_ins", "turn_", "tt_", "mod_latch", "dock_")
def stationary(k): return k.startswith(STAT) and k != "turn_brush_bar"

zw = F["zw"]
def ROLL(ph):
    """the wrist roll that keeps the bar axis along the lathe z; the gripper is turned 180 degrees (the bar is symmetric) at the input station so its module points away from the spindle drive (README 123), ramping in between the chuck and the station"""
    w = min(1.0, max(0.0, (ph+168.4)/(PHI_S+168.4)))
    return -180.0-ph+180.0*w
def TOOLM(ph, ex, li):
    """tool placed on the cached tool meshes (built at ext 0, lift 0, roll F.roll): turntable, boom, lift and a roll about the wrist axis at x 610+ext"""
    return TO_LATHE @ Rz(ph) @ Tm(610+ex, 0, li) @ Rz(ROLL(ph)-F["roll"]) @ Tm(-610, 0, 0)
M_tool_F = TOOLM(F["phi"], F["ext"], F["lift"])
def carried(phi, ext, lift):
    """a shape drawn as at the chuck pose (bar on the lathe axis, gripper holding it at its centre) -> the same shape carried by the gripper at this pose"""
    return TOOLM(phi, ext, lift) @ np.linalg.inv(M_tool_F)
PLACED = carried(PHI_O, EXT_S, F["lift_pick"])           # where the finished part is put down in the station vees

# ---------------------------------------------------------------- VTK
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray
from vtkmodules.vtkCommonMath import vtkMatrix4x4
from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow, vtkWindowToImageFilter
from vtkmodules.vtkIOImage import vtkPNGWriter
import vtkmodules.vtkRenderingOpenGL2, vtkmodules.vtkInteractionStyle   # noqa: registers the OpenGL backend

def poly(mesh):
    V, T = mesh
    pts = vtkPoints()
    for v in V: pts.InsertNextPoint(*v)
    cells = vtkCellArray()
    for t in T:
        cells.InsertNextCell(3); [cells.InsertCellPoint(int(i)) for i in t]
    pd = vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    nf = vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(35); nf.SplittingOn(); nf.Update()
    return nf.GetOutput()

def actor(pd, rgb, opacity=1.0):
    mp = vtkPolyDataMapper(); mp.SetInputData(pd)
    ac = vtkActor(); ac.SetMapper(mp); ac.GetProperty().SetColor(*rgb); ac.GetProperty().SetOpacity(opacity)
    ac.GetProperty().SetSpecular(0.3); ac.GetProperty().SetSpecularPower(20)
    return ac

def set_matrix(ac, M):
    vm = vtkMatrix4x4()
    for i in range(4):
        for j in range(4): vm.SetElement(i, j, float(M[i, j]))
    tr = vtkTransform(); tr.SetMatrix(vm); ac.SetUserTransform(tr)

COL = dict(lathe=(0.62, 0.66, 0.72), station=(0.45, 0.55, 0.7), arm=(0.9, 0.55, 0.2), tool=(0.8, 0.3, 0.2), stock=(0.85, 0.85, 0.9))
ren = vtkRenderer(); ren.SetBackground(0.97, 0.97, 0.98); ren.SetBackground2(0.8, 0.85, 0.92); ren.GradientBackgroundOn()
win = vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(W, H); win.SetMultiSamples(4)

lathe_act = {k: actor(poly(o["mesh"]), COL["lathe"]) for k, o in cache["L"].items() if len(o["mesh"][1])}
st_act = {k: actor(poly(o["mesh"]), COL["station"]) for k, o in cache["S"].items() if len(o["mesh"][1])}
arm_act = {k: actor(poly(o["mesh"]), COL["arm"]) for k, o in cache["A"].items() if len(o["mesh"][1])}
tool_act = {j: {k: actor(poly(o["mesh"]), COL["tool"]) for k, o in D.items() if len(o["mesh"][1])} for j, D in cache["T"].items()}
for D in (lathe_act, st_act, arm_act): [ren.AddActor(x) for x in D.values()]
for J in tool_act.values(): [ren.AddActor(x) for x in J.values()]
for x in st_act.values(): set_matrix(x, np.eye(4))
stock_ac = [None]
cam = ren.GetActiveCamera()
_d = np.array([float(v) for v in a.cam.split(",")]); _d /= np.linalg.norm(_d)
_c = np.array([float(v) for v in a.focus.split(",")])
cam.SetFocalPoint(*_c); cam.SetPosition(*(_c+_d*a.dist)); cam.SetViewUp(0, 1, 0); cam.SetViewAngle(30)
def vis_tool(j):
    for jj, D in tool_act.items():
        for x in D.values(): x.SetVisibility(jj == j)

def draw(i, f, path):
    ph, ex, li = f["phi"], f["ext"], f["lift"]
    for k, x in lathe_act.items():
        d = cache["L"][k]["d"]; v = np.zeros(3)
        for n, val in (("zc", f["zc"]-PARK_Z), ("c", f["c"]), ("r", f["r"]-R_OPEN)):
            if d.get(n) is not None: v += d[n]*val
        set_matrix(x, Tm(*v))
    for k, x in arm_act.items():
        d = cache["A"][k]["d"]; v = np.zeros(3)
        for n, val in (("lift", li), ("ext", ex)):
            if d.get(n) is not None: v += d[n]*val
        set_matrix(x, TO_LATHE @ (np.eye(4) if stationary(k) else Rz(ph)) @ Tm(*v))
    j = min(tool_act, key=lambda q: abs(q-f["jaws"])); vis_tool(j)
    for x in tool_act[j].values(): set_matrix(x, TOOLM(ph, ex, li))
    Mc = carried(ph, ex, li)
    if stock_ac[0] is not None: ren.RemoveActor(stock_ac[0])
    sol = stock_solid(f["cut"], f["zc"], f["active"])
    ac = actor(poly(tess(sol, 0.4)), COL["stock"])
    # at the chuck the stock lies along the lathe z as drawn (the gripper holds it at its centre); carried, it moves with the gripper
    ac_M = Mc if f["bar"] == "carried" else PLACED if f["bar"] == "placed" else np.eye(4)
    set_matrix(ac, ac_M); ren.AddActor(ac); stock_ac[0] = ac
    ren.ResetCameraClippingRange()
    win.Render()
    wf = vtkWindowToImageFilter(); wf.SetInput(win); wf.ReadFrontBufferOff(); wf.Update()
    w = vtkPNGWriter(); w.SetFileName(path); w.SetInputConnection(wf.GetOutputPort()); w.Write()


def world_bb(V, M):
    P = V@M[:3, :3].T+M[:3, 3]; return P.min(0), P.max(0)
def screen(step):
    """bounding-box contacts (coarse: a box is bigger than its part) of moving things against the lathe and stations"""
    static = []
    for k, o in cache["L"].items():
        if len(o["mesh"][1]): static.append(("lathe."+k, world_bb(o["mesh"][0], Tm(*(o["d"].get("zc", np.zeros(3))*0)))))
    for k, o in cache["S"].items():
        if len(o["mesh"][1]): static.append(("station."+k, world_bb(o["mesh"][0], np.eye(4))))
    hits = {}
    for i in range(0, len(frames), step):
        f = frames[i]; ph, ex, li = f["phi"], f["ext"], f["lift"]
        if f["zc"] != PARK_Z: continue
        mov = []
        for k, o in cache["A"].items():
            if stationary(k) or not len(o["mesh"][1]): continue
            v = np.zeros(3)
            for n, val in (("lift", li), ("ext", ex)):
                if o["d"].get(n) is not None: v += o["d"][n]*val
            mov.append(("arm."+k, world_bb(o["mesh"][0], TO_LATHE@Rz(ph)@Tm(*v))))
        j = min(cache["T"], key=lambda q: abs(q-f["jaws"]))
        for k, o in cache["T"][j].items():
            if len(o["mesh"][1]): mov.append(("tool."+k, world_bb(o["mesh"][0], TOOLM(ph, ex, li))))
        for name, (lo, hi) in mov:
            for sn, (slo, shi) in static:
                if np.all(lo < shi-0.5) and np.all(slo < hi-0.5):
                    hits.setdefault((name, sn), []).append(i)
    # pairs that are also in contact at the verified chuck pose (frame 53, exact check by chuck_load.py) or at the start (arm over the station) are box looseness or intended: drop them
    ref = {kk for kk, fs in hits.items() if any(abs(q-53) < 3 or q < 3 for q in fs)}
    hits = {kk: fs for kk, fs in hits.items() if kk not in ref}
    print(len(ref), "pairs also touch at the verified pose or at the start: ignored")
    for (n1, n2), fs in sorted(hits.items()):
        print(f"{n1:28s} x {n2:28s} frames {fs[0]}..{fs[-1]} ({len(fs)} sampled)")
    print(len(hits), "box contacts")
if a.check:
    screen(a.check); sys.exit()

V0 = cq.Vector(0, 0, 0); VX = cq.Vector(1, 0, 0); VZ = cq.Vector(0, 0, 1)
def vec(*t): return cq.Vector(*[float(x) for x in t])
def fwd(sh, ph, v, rotate_table=True):
    """dock frame point -> lathe frame: translate v, turn by phi about z (unless the part is stationary), then to_lathe"""
    sh = sh.translate(vec(*v))
    if rotate_table: sh = sh.rotate(V0, VZ, ph)
    return sh.rotate(V0, VX, -90).translate(vec(*DOCK))
def inv_tool(sh):
    sh = sh.translate(vec(*(-np.array(DOCK)))).rotate(V0, VX, 90).rotate(V0, VZ, -F["phi"])
    return sh.translate(vec(-F["ext"], 0, -F["lift"]))
def carry_to(sh_base, ph, ex, li):
    """a shape in the tool base frame -> lathe frame at this pose (roll about the wrist axis)"""
    sh = sh_base.translate(vec(-610, 0, 0)).rotate(V0, VZ, ROLL(ph)-F["roll"]).translate(vec(610+ex, 0, li))
    return sh.rotate(V0, VZ, ph).rotate(V0, VX, -90).translate(vec(*DOCK))
def exact(step):
    import lathe, stations, arm, importlib
    print("building the world (about 1 minute) ..."); sys.stdout.flush()
    world = {"lathe."+k: v for k, v in lathe_all(PARK_Z, 0.0, R_OPEN).items()}
    world.update({"station."+k: v for k, v in stations.items(arm=False).items()})
    shut = {k: v for k, v in lathe_all(PARK_Z, 0.0, R_SHUT).items() if k in ("jaw0", "jaw1", "jaw2", "pin0", "pin1", "pin2", "ring")}
    worlds = {True: world, False: {**world, **{"lathe."+k: v for k, v in shut.items()}}}
    A0 = stations.arm_dock(0, F["lift"], 0.0)
    bar_w = cq.Workplane().add(cq.Solid.makeCylinder(BAR_D/2, 370, cq.Vector(0, 0, BAR_ZC-185), cq.Vector(0, 0, 1)))
    part_w = stock_solid(len(PASS_R), PARK_Z, False)                                  # the finished part, drawn as at the chuck
    def carried_shape(sh_lathe, ph, ex, li):          # a shape drawn as at the chuck pose -> carried by the gripper at this pose
        return carry_to(inv_tool(sh_lathe), ph, ex, li)
    placed_w = carried_shape(part_w.val(), PHI_O, EXT_S, F["lift_pick"])
    wbbs = {o: {k: v.val().BoundingBox() for k, v in w.items()} for o, w in worlds.items()}
    def boxes(b1, b2): return not (b1.xmin > b2.xmax or b2.xmin > b1.xmax or b1.ymin > b2.ymax or b2.ymin > b1.ymax or b1.zmin > b2.zmax or b2.zmin > b1.zmax)
    tools = {}
    bad = {}
    todo = [i for i, f in enumerate(frames) if f["zc"] == PARK_Z and not f["active"]]
    todo = todo[::step]+[todo[-1]]
    for i in todo:
        f = frames[i]; ph, ex, li = f["phi"], f["ext"], f["lift"]
        mov = {}
        for k, p in A0.items():
            if stationary(k): continue
            o = cache["A"].get(k); v = o["d"].get("ext") if o else None
            v = np.zeros(3) if v is None else v*ex
            mov["arm."+k] = fwd(p.val(), ph, v)
        j = min((J_PART, J_BAR, 16.0, J_OPEN), key=lambda q: abs(q-f["jaws"]))
        for k, p in arm.tool(0, 0, F["roll"], "barpad", j, PAD_EDGE).items():      # base tool, then roll about the wrist axis
            mov["tool."+k] = carry_to(p.translate((0, 0, F["z0"]+91.5+stations.DRUM)).val(), ph, ex, li)
        obj = bar_w if f["cut"] == 0 else part_w                                       # the raw bar before the first pass, the turned part after (frames with the saddle at work are not tested)
        if f["bar"] == "carried":
            mov["bar"] = carried_shape(obj.val(), ph, ex, li)
        hit = []
        opened = f["r"] > 48
        world = dict(worlds[opened]); wbb = dict(wbbs[opened])
        if f["bar"] == "chuck":
            world["bar_in_chuck"] = obj; wbb["bar_in_chuck"] = obj.val().BoundingBox()
        if f["bar"] == "placed":
            world["part_placed"] = cq.Workplane().add(placed_w); wbb["part_placed"] = placed_w.BoundingBox()
        for n, sh in mov.items():
            b = sh.BoundingBox()
            for wn, wb in wbb.items():
                if not boxes(b, wb): continue
                try: v = sh.intersect(world[wn].val()).Volume()
                except Exception: v = -1
                if v > 0.5: hit.append((n, wn, round(v, 1)))
        for h in hit: bad.setdefault(h[:2], []).append((i, h[2]))
        print("frame", i, "phi %.1f ext %.1f lift %.0f jaws %.1f bar %s" % (ph, ex, li, f["jaws"], f["bar"]), "clashes", hit); sys.stdout.flush()
    print("TOTAL pairs in clash:", {k: (v[0][0], v[-1][0], max(x for _, x in v)) for k, v in bad.items()})
if a.exact:
    exact(a.exact); sys.exit()

def cut_check(step):
    """carriage, turret and the bar as cut so far against the lathe, with the saddle away from its parking place; pairs that also touch when it is parked are the known ones of lathe.py"""
    import lathe
    def hits(f):
        it = lathe.items(f["zc"], f["c"], False, f["r"]); it["stock"] = stock_solid(f["cut"], f["zc"], f["active"])
        return [o for o in lathe.overlaps(it, {"stock"} | lathe.MOVING)]
    todo = [i for i, f in enumerate(frames) if f["zc"] != PARK_Z]
    known = {o[:2] for o in hits(dict(frames[todo[0]-1], active=False))}; n = 0
    print("known pairs with the saddle parked:", sorted(known))
    for i in sorted(set(todo[::step]+[todo[-1]]+[j for j in todo if frames[j]["active"] != frames[j-1]["active"]])):       # with the first frame of every cut and of every retreat
        f = frames[i]; new = [o for o in hits(f) if o[:2] not in known]; n += len(new)
        print(f"frame {i} zc {f['zc']:.0f} c {f['c']:.1f} tip z {f['zc']+TIP_DZ:.0f} r {f['c']+10:.1f} {'cutting' if f['active'] else ''} clashes {new}"); sys.stdout.flush()
    print("TOTAL new clashes:", n)
if a.cut:
    cut_check(a.cut); sys.exit()

todo = [int(v) for v in a.frames.split(",")] if a.frames else range(len(frames))
for i in todo:
    path = os.path.join(a.out, f"f{i:04d}.png")
    draw(i, frames[i], path)
    if i % 20 == 0 or a.frames: print("frame", i, "of", len(frames)); sys.stdout.flush()
if a.video:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", os.path.join(a.out, "f%04d.png"), *(["-c:v", "libvpx-vp9", "-crf", "15", "-b:v", "0", "-row-mt", "1", "-pix_fmt", "yuv420p"] if a.video.endswith(".webm") else ["-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p"]), a.video], check=True)
    print("wrote", a.video)
