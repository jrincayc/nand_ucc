"""Plane-wave-free Gaussian-basis periodic DFT (pyscf, PBE, GTH pseudopotentials) band structures.
Usage: python3 bands_dft.py MATERIAL   (si, ge, cu2o, pbs)  -> out/MATERIAL_bands.csv and prints gap summary.
PBE underestimates gaps (Cu2O: about 0.5 eV against 2.17 eV measured); no spin-orbit coupling (matters for Ge and PbS)."""
import sys, os, numpy as np
from pyscf.pbc import gto, dft
from pyscf.data.nist import HARTREE2EV
m = sys.argv[1]
mesh = int(os.environ.get("KMESH", "3")); basis = os.environ.get("BASIS", "gth-dzvp")
S = {  # name: (a Angstrom, lattice vectors in units of a, atoms (symbol, frac coords in the primitive cell given as cartesian fractions of a), path)
 "si":  (5.431, [[0,.5,.5],[.5,0,.5],[.5,.5,0]], [("Si",(0,0,0)),("Si",(.25,.25,.25))], "fcc"),
 "ge":  (5.658, [[0,.5,.5],[.5,0,.5],[.5,.5,0]], [("Ge",(0,0,0)),("Ge",(.25,.25,.25))], "fcc"),
 "pbs": (5.936, [[0,.5,.5],[.5,0,.5],[.5,.5,0]], [("Pb",(0,0,0)),("S",(.5,.5,.5))], "fcc"),
 "cu2o":(4.2696,[[1,0,0],[0,1,0],[0,0,1]], [("O",(0,0,0)),("O",(.5,.5,.5)),("Cu",(.25,.25,.25)),("Cu",(.75,.75,.25)),("Cu",(.75,.25,.75)),("Cu",(.25,.75,.75))], "sc"),
}[m]
a, lat, atoms, path = S
cell = gto.Cell()
cell.unit = "A"; cell.a = np.array(lat) * a
cell.atom = [(s, tuple(np.array(c) * a)) for s, c in atoms]
cell.basis = basis; cell.pseudo = "gth-pbe"; cell.verbose = 3; cell.precision = float(os.environ.get("PREC", "1e-7"))
cell.build()
kpts = cell.make_kpts([mesh] * 3)
mf = dft.KRKS(cell, kpts)
if os.environ.get("DF", "0") == "1": mf = mf.density_fit()   # default is plane-wave FFT density (fast for a pure GGA with GTH pseudopotentials)
mf.xc = "pbe"
mf.conv_tol = 1e-7; mf.max_cycle = 60
mf.kernel()
if not mf.converged: print("WARNING: SCF not converged")
# band path (fractions of reciprocal vectors)
if path == "fcc":
    pts = [("L", [.5,.5,.5]), ("G", [0,0,0]), ("X", [.5,0,.5]), ("W", [.5,.25,.75]), ("K", [.375,.375,.75]), ("G", [0,0,0])]
else:
    pts = [("G", [0,0,0]), ("X", [.5,0,0]), ("M", [.5,.5,0]), ("G", [0,0,0]), ("R", [.5,.5,.5]), ("X", [.5,0,0])]
kl, labels = [], []
for (n0, p0), (n1, p1) in zip(pts, pts[1:]):
    for t in np.linspace(0, 1, 12, endpoint=False):
        kl.append(np.array(p0) * (1 - t) + np.array(p1) * t); labels.append(n0 if t == 0 else "")
kl.append(np.array(pts[-1][1])); labels.append(pts[-1][0])
kabs = cell.get_abs_kpts(np.array(kl))
e_k = mf.get_bands(kabs)[0]
e = np.array(e_k) * HARTREE2EV
nocc = cell.nelectron // 2
vbm = e[:, nocc - 1].max(); cbm = e[:, nocc].min()
iv, ic = e[:, nocc - 1].argmax(), e[:, nocc].argmin()
os.makedirs("out", exist_ok=True)
with open(f"out/{m}_bands.csv", "w") as f:
    f.write("k_index,label," + ",".join(f"band{n+1}" for n in range(max(0, nocc - 6), nocc + 6)) + "\n")
    for i in range(len(kl)):
        f.write(f"{i},{labels[i]}," + ",".join(f"{e[i, n]-vbm:.4f}" for n in range(max(0, nocc - 6), nocc + 6)) + "\n")
dg = min(e[:, nocc][i] - e[:, nocc - 1][i] for i in range(len(kl)))
print(f"RESULT {m}: basis {basis} kmesh {mesh}: VBM at path index {iv} ({labels[iv] or kl[iv]}), CBM at {ic} ({labels[ic] or kl[ic]}), indirect gap {cbm-vbm:.3f} eV, minimum direct gap on the path {dg:.3f} eV, valence top width etc in out/{m}_bands.csv")
