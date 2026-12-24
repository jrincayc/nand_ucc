"""Figures for the lathe and arm report (README step 124): offscreen VTK pictures from the animation cache, with clipped (cutaway) parts and labels.
Run from cadquery/:  python report_figs.py CACHE_DIR OUT_DIR [figure names ...]
CACHE_DIR holds anim_cache.pkl (made by animate.py); the meshes, motion deltas and tool meshes come from it, so nothing is rebuilt here."""
import math, os, pickle, sys
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray, vtkPlane
from vtkmodules.vtkCommonMath import vtkMatrix4x4
from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersCore import vtkPolyDataNormals, vtkClipPolyData
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow, vtkWindowToImageFilter, vtkProperty
from vtkmodules.vtkIOImage import vtkPNGWriter
import vtkmodules.vtkRenderingOpenGL2, vtkmodules.vtkInteractionStyle   # noqa

CACHE, OUT = sys.argv[1], sys.argv[2]
WANT = sys.argv[3:]
os.makedirs(OUT, exist_ok=True)
cache = pickle.load(open(os.path.join(CACHE, "anim_cache.pkl"), "rb"))
F = cache["F"]
PARK_Z, R_OPEN, R_SHUT = -620.0, 50.0, 45.5
import sys as _s

# ------------------------------------------------------------ transforms (as in animate.py)
def Tm(x, y, z):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M
def Rz(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); M = np.eye(4); M[0, 0], M[0, 1], M[1, 0], M[1, 1] = c, -s, s, c; return M
RX = np.eye(4); RX[1, 1], RX[1, 2], RX[2, 1], RX[2, 2] = 0, 1, -1, 0
import stations as _st
DOCK = (_st.DOCK[0], _st.DOCKY, _st.DOCK[1])
TO_LATHE = Tm(*DOCK) @ RX
STAT = ("arm_base", "arm_slide", "arm_screw", "arm_deck", "arm_ring", "arm_pin", "pin", "pin_ins", "turn_", "tt_", "mod_latch", "dock_")
def stationary(k): return k.startswith(STAT) and k != "turn_brush_bar"
def ROLL(ph, phi_s=-84.35):
    w = min(1.0, max(0.0, (ph+168.4)/(phi_s+168.4)))
    return -180.0-ph+180.0*w
def TOOLM(ph, ex, li): return TO_LATHE @ Rz(ph) @ Tm(610+ex, 0, li) @ Rz(ROLL(ph)-F["roll"]) @ Tm(-610, 0, 0)

# ------------------------------------------------------------ scene objects
class Obj:
    def __init__(s, name, mesh, M, rgb, group, clip=None, opacity=1.0, cap=None):
        s.name, s.mesh, s.M, s.rgb, s.group, s.clip, s.opacity, s.cap = name, mesh, M, rgb, group, clip, opacity, cap
    def centre(s):
        V = s.mesh[0]; P = V@s.M[:3, :3].T+s.M[:3, 3]; return (P.min(0)+P.max(0))/2

def lathe_objs(zc=-330.0, c=0.0, r=R_SHUT, only=None):
    out = []
    for k, o in cache["L"].items():
        if not len(o["mesh"][1]): continue
        d = o["d"]; v = np.zeros(3)
        for n, val in (("zc", zc-PARK_Z), ("c", c), ("r", r-R_OPEN)):
            if d.get(n) is not None: v += d[n]*val
        out.append(Obj(k, o["mesh"], Tm(*v), None, "lathe"))
    return out

def arm_objs(phi=F["phi"], ext=F["ext"], lift=F["lift"], jaws=0.0):
    out = []
    for k, o in cache["A"].items():
        if not len(o["mesh"][1]): continue
        d = o["d"]; v = np.zeros(3)
        for n, val in (("lift", lift), ("ext", ext)):
            if d.get(n) is not None: v += d[n]*val
        out.append(Obj(k, o["mesh"], TO_LATHE @ (np.eye(4) if stationary(k) else Rz(phi)) @ Tm(*v), None, "arm"))
    j = min(cache["T"], key=lambda q: abs(q-jaws))
    for k, o in cache["T"][j].items():
        if len(o["mesh"][1]): out.append(Obj("tool." + k, o["mesh"], TOOLM(phi, ext, lift), None, "tool"))
    return out

def station_objs():
    return [Obj(k, o["mesh"], np.eye(4), None, "station") for k, o in cache["S"].items() if len(o["mesh"][1])]

def bar_obj(z0=-57.0, length=370.0, r=47.5, M=None):
    import cadquery as cq
    s = cq.Solid.makeCylinder(r, length, cq.Vector(0, 0, z0-length), cq.Vector(0, 0, 1))
    v, t = s.tessellate(0.3, 0.3)
    return Obj("bar", (np.array([(q.x, q.y, q.z) for q in v]), np.array(t)), np.eye(4) if M is None else M, None, "stock")

# ------------------------------------------------------------ colours
def colour(o):
    n = o.name
    if o.group == "stock": return (0.88, 0.88, 0.92)
    if o.group == "station": return (0.35, 0.55, 0.45)
    if o.group == "tool": return (0.82, 0.30, 0.22)
    if o.group == "arm": return (0.92, 0.62, 0.22)
    if n in ("spindle", "ring", "jaw0", "jaw1", "jaw2", "pin0", "pin1", "pin2", "worm", "worm_collar", "worm_shaft", "plunger", "nut0", "nut1", "nut_cam", "spacer", "stud"): return (0.78, 0.25, 0.2)
    if n.startswith(("det", "ec_")): return (0.7, 0.4, 0.5)
    if n in ("bar_front", "bar_rear", "base", "end_front", "end_rear", "back_plate", "front_block", "rear_block", "front_cap", "rear_cap", "bush_a0") or n.startswith(("front_bush", "rear_bush", "keeper", "foot", "tie")): return (0.55, 0.6, 0.66)
    if n in ("saddle", "cross_slide", "apron", "cross_gib", "way_gib") or n.startswith(("t_", "turning", "boring", "parting", "probe", "xmod", "xbr", "x_", "cross_", "wbush")): return (0.25, 0.55, 0.62)
    if n.startswith(("mot", "motor", "sd_", "g_", "a_", "b_", "a0", "a1", "a2", "b0", "b1", "b2", "sh_", "cluster", "collar", "sleeve", "pulley", "flat_belt", "counter", "jack", "plate_", "shaft", "drive", "out_shaft", "bush_", "crank", "dog", "pk_", "worm", "lead", "ls_", "half", "hn_", "thrust", "coupling")): return (0.88, 0.7, 0.28)
    if n.startswith(("cb_", "cx_", "sel_", "jn_", "tw_", "t_strip")): return (0.55, 0.45, 0.7)
    if n.startswith(("pan", "chip", "wp_", "xw_", "ls_felt")): return (0.45, 0.65, 0.4)
    return (0.62, 0.66, 0.72)

# ------------------------------------------------------------ rendering
def to_poly(mesh):
    V, T = mesh
    pts = vtkPoints()
    for v in V: pts.InsertNextPoint(*[float(q) for q in v])
    cells = vtkCellArray()
    for t in T:
        cells.InsertNextCell(3); [cells.InsertCellPoint(int(i)) for i in t]
    pd = vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    return pd

def vmat(M):
    vm = vtkMatrix4x4()
    for i in range(4):
        for j in range(4): vm.SetElement(i, j, float(M[i, j]))
    tr = vtkTransform(); tr.SetMatrix(vm); return tr

def rgb_of(o): return o.rgb or colour(o)

def render(objs, path, cam_pos, focus, view_angle=30, size=(1500, 950), clip=None, clip_names=None, labels=(), up=(0, 1, 0),
           bg=((0.99, 0.99, 1.0), (0.86, 0.9, 0.95)), title=None, hide=None, scale_bar=None, parallel=None):
    """clip=(origin, normal) in world coordinates: parts in clip_names (or all when None) are cut and the removed side is gone; the inside of cut parts shows in a dark cut colour."""
    ren = vtkRenderer(); ren.SetBackground(*bg[0]); ren.SetBackground2(*bg[1]); ren.GradientBackgroundOn()
    win = vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(*size); win.SetMultiSamples(4)
    anchors = {}
    shown = {}
    for o in objs:
        if hide and hide(o): continue
        shown[o.name] = o
        rgb = o.rgb or colour(o)
        if o.cap is not None:
            ax, off = o.cap; V, T = o.mesh
            flat = np.abs(V[T][:, :, ax]-off).max(1) < 1e-3
            V = V@o.M[:3, :3].T+o.M[:3, 3]
            base = rgb_of(o); capc = tuple(0.7*b+0.3*1.0 for b in base)
            for sel, col in ((flat, capc), (~flat, base)):
                if not sel.any(): continue
                nf = vtkPolyDataNormals(); nf.SetInputData(to_poly((V, T[sel]))); nf.SetFeatureAngle(35); nf.SplittingOn(); nf.Update()
                mp = vtkPolyDataMapper(); mp.SetInputData(nf.GetOutput()); ac = vtkActor(); ac.SetMapper(mp)
                pr = ac.GetProperty(); pr.SetColor(*col); pr.SetSpecular(0.1 if sel is flat else 0.25)
                if sel is flat: pr.SetAmbient(0.55); pr.SetDiffuse(0.5)
                ren.AddActor(ac)
            continue
        pd = to_poly(o.mesh)
        cut = clip is not None and (clip_names is None or clip_names(o))
        if cut:
            # clip in world space: transform the mesh first, then clip with the plane
            V, T = o.mesh; P = V@o.M[:3, :3].T+o.M[:3, 3]
            pd = to_poly((P, T))
            pl = vtkPlane(); pl.SetOrigin(*clip[0]); pl.SetNormal(*clip[1])
            cp = vtkClipPolyData(); cp.SetInputData(pd); cp.SetClipFunction(pl); cp.SetInsideOut(1); cp.Update()
            pd = cp.GetOutput()
            if pd.GetNumberOfPoints() == 0: continue
        nf = vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(35); nf.SplittingOn(); nf.Update()
        mp = vtkPolyDataMapper(); mp.SetInputData(nf.GetOutput())
        ac = vtkActor(); ac.SetMapper(mp)
        pr = ac.GetProperty(); pr.SetColor(*rgb); pr.SetOpacity(o.opacity); pr.SetSpecular(0.25); pr.SetSpecularPower(20)
        if cut:
            bp = vtkProperty(); bp.SetColor(0.30, 0.20, 0.18); bp.SetAmbient(0.6); bp.SetDiffuse(0.4); ac.SetBackfaceProperty(bp)
        else:
            ac.SetUserTransform(vmat(o.M))
        ren.AddActor(ac)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*focus); cam.SetPosition(*cam_pos); cam.SetViewUp(*up)
    if parallel: cam.ParallelProjectionOn(); cam.SetParallelScale(parallel)
    else: cam.SetViewAngle(view_angle)
    ren.ResetCameraClippingRange(); win.Render()
    from vtkmodules.util.numpy_support import vtk_to_numpy
    zf = vtkWindowToImageFilter(); zf.SetInput(win); zf.SetInputBufferTypeToZBuffer(); zf.ReadFrontBufferOff(); zf.Update()
    zimg = zf.GetOutput(); zd = zimg.GetDimensions()
    ZB = vtk_to_numpy(zimg.GetPointData().GetScalars()).reshape(zd[1], zd[0])
    def visible_anchor(o):
        V = o.mesh[0]; P = V@o.M[:3, :3].T+o.M[:3, 3]
        if len(P) > 4000: P = P[np.linspace(0, len(P)-1, 4000).astype(int)]
        pts = []
        for p in P:
            ren.SetWorldPoint(float(p[0]), float(p[1]), float(p[2]), 1.0); ren.WorldToDisplay(); x, y, z = ren.GetDisplayPoint()
            xi, yi = int(round(x)), int(round(y))
            if 1 <= xi < zd[0]-1 and 1 <= yi < zd[1]-1 and abs(ZB[yi-1:yi+2, xi-1:xi+2]-z).min() < 4e-4: pts.append((x, y, p))
        if not pts: return None
        xy = np.array([(a, b) for a, b, _ in pts]); med = np.median(xy, 0)
        j = int(np.argmin(((xy-med)**2).sum(1))); return pts[j][2]
    labels = [(tx, (visible_anchor(shown[an]) if isinstance(an, str) and an in shown else an), pos) for tx, an, pos in labels]
    labels = [(tx, an, pos) for tx, an, pos in labels if an is not None and not isinstance(an, str)]
    wf = vtkWindowToImageFilter(); wf.SetInput(win); wf.ReadFrontBufferOff(); wf.Update()
    w = vtkPNGWriter(); w.SetFileName(path); w.SetInputConnection(wf.GetOutputPort()); w.Write()
    # labels
    im = Image.open(path).convert("RGB"); dr = ImageDraw.Draw(im)
    try: font = ImageFont.truetype("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", 22); fb = ImageFont.truetype("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf", 26)
    except Exception:
        try: font = ImageFont.truetype("DejaVuSans.ttf", 22); fb = ImageFont.truetype("DejaVuSans-Bold.ttf", 26)
        except Exception: font = fb = ImageFont.load_default()
    Wd, Ht = size
    def project(p):
        ren.SetWorldPoint(float(p[0]), float(p[1]), float(p[2]), 1.0); ren.WorldToDisplay(); x, y, _ = ren.GetDisplayPoint(); return x, Ht-y
    for text, anchor, pos in labels:                  # anchor: world point; pos: (fx, fy) of the text's left-middle in the picture
        ax, ay = project(anchor); tx, ty = pos[0]*Wd, pos[1]*Ht
        tw = dr.textlength(text, font=font)
        x0 = tx; xe = tx+tw
        sx = x0-6 if ax < (x0+xe)/2 else xe+6
        dr.line([(ax, ay), (sx, ty)], fill=(30, 30, 30), width=2)
        dr.ellipse([ax-5, ay-5, ax+5, ay+5], fill=(220, 40, 40), outline=(0, 0, 0))
        dr.rectangle([x0-6, ty-16, xe+6, ty+16], fill=(255, 255, 255), outline=(30, 30, 30))
        dr.text((x0, ty-13), text, fill=(0, 0, 0), font=font)
    if title:
        dr.rectangle([0, 0, Wd, 44], fill=(255, 255, 255)); dr.text((14, 8), title, fill=(0, 0, 0), font=fb)
    im.save(path)
    return anchors

def find(objs, name):
    for o in objs:
        if o.name == name: return o
    raise KeyError(name)
def at(objs, name, off=(0, 0, 0)): return tuple(find(objs, name).centre()+np.array(off))

FIGS = {}
def fig(f): FIGS[f.__name__] = f; return f


def sectioned(solids, axis, offset, groups=None, keep_low=True, M=None):
    """solids: {name: cq Workplane/Shape} in the world frame; cut away the side beyond `offset` on `axis` (0 x, 1 y, 2 z), return Objs with caps"""
    import cadquery as cq
    big = 5000.0
    c = [0.0, 0.0, 0.0]; c[axis] = offset+big/2 if keep_low else offset-big/2
    dims = [big]*3; dims[axis] = big
    box = cq.Workplane("XY").box(*dims).translate(tuple(c))
    out = []
    for k, w in solids.items():
        try:
            cutw = w.cut(box)
            if not cutw.solids().vals(): continue
            v, t = [], []
            n = 0
            for s in cutw.solids().vals():
                vv, tt = s.tessellate(0.4, 0.35)
                v += [(q.x, q.y, q.z) for q in vv]; t += [(i+n, j+n, kk+n) for i, j, kk in tt]; n += len(vv)
            if not t: continue
            out.append(Obj(k, (np.array(v, float), np.array(t, int)), M if M is not None else np.eye(4), None, (groups or {}).get(k, "lathe"), cap=(axis, offset)))
        except Exception as e:
            print("cut failed", k, e)
    return out

if __name__ == "__main__":
    sys.modules["report_figs"] = sys.modules[__name__]
    import figs_defs  # noqa: figure definitions live next to this file
    names = WANT or list(figs_defs.FIGS)
    R = sys.modules[__name__]
    for n in names:
        print("figure", n); sys.stdout.flush()
        figs_defs.FIGS[n](R)
