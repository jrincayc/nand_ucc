"""Copper: bulk bands and Cu(111) slab work function (pyscf, PBE, GTH, plane-wave FFT density, Gaussian smearing).
Usage: python3 -u cu_metal.py bulk | slab      env: KMESH (bulk 6, slab in-plane 4), BASIS (gth-dzvp-molopt-sr), NL layers (5), VAC Angstrom (12), SIGMA Ha (0.01)
Work function = vacuum level - Fermi level.  The vacuum level is the plane-averaged (Hartree + local pseudopotential) potential in the vacuum gap,
with the G=0 terms removed, which is the zero that pyscf's eigenvalues use (fft.get_pp: 'G=0 removed').  Check: measured Cu(111) 4.94 eV."""
import sys, os, numpy as np
from pyscf.pbc import gto, dft, tools
from pyscf.pbc.gto import pseudo
from pyscf.data.nist import HARTREE2EV
mode = sys.argv[1]; basis = os.environ.get("BASIS", "gth-dzvp-molopt-sr"); sig = float(os.environ.get("SIGMA", "0.01"))
a = 3.615
cell = gto.Cell(); cell.unit = "A"; cell.basis = basis; cell.pseudo = "gth-pbe"; cell.verbose = 3
cell.precision = float(os.environ.get("PREC", "1e-6"))
if mode == "bulk":
    cell.a = np.array([[0,.5,.5],[.5,0,.5],[.5,.5,0]]) * a; cell.atom = [("Cu", (0, 0, 0))]
    km = [int(os.environ.get("KMESH", "6"))] * 3
else:
    NL = int(os.environ.get("NL", "5")); vac = float(os.environ.get("VAC", "12"))
    ain = a / 2 ** 0.5; d = a / 3 ** 0.5
    a1 = np.array([ain, 0, 0]); a2 = np.array([ain / 2, ain * 3 ** 0.5 / 2, 0])
    cell.a = np.array([a1, a2, [0, 0, NL * d + vac]])
    cell.atom = [("Cu", tuple(i * (a1 + a2) / 3 + np.array([0, 0, i * d + vac / 2]))) for i in range(NL)]
    k = int(os.environ.get("KMESH", "4")); km = [k, k, 1]
cell.build()
kpts = cell.make_kpts(km)
mf = dft.KRKS(cell, kpts); mf.xc = "pbe"
mf = mf.smearing(sigma=sig, method="gaussian") if hasattr(mf, "smearing") else dft.addons.smearing_(mf, sigma=sig, method="gaussian")
mf.conv_tol = 1e-7; mf.max_cycle = 80
mf.chkfile = f"out/cu_{mode}.chk"   # so a failure after the SCF does not cost the SCF again (pyscf: mf.update(chkfile) reloads the density)
mf.kernel()
# Fermi level: computed here from the converged eigenvalues (Gaussian smearing, same sigma, electron count = cell.nelectron) so that it does not depend on
# which attribute pyscf versions use ('mu' older, 'mu0' in 2.15); pyscf's own value, if present, is printed for comparison.
from scipy.special import erfc
from scipy.optimize import brentq
eks = np.array([np.asarray(e) for e in mf.mo_energy_kpts]) if hasattr(mf, "mo_energy_kpts") else np.array([np.asarray(e) for e in mf.mo_energy])
nk = len(eks)
mu = brentq(lambda m: 2.0 * np.sum(0.5 * erfc((eks - m) / sig)) / nk - cell.nelectron, eks.min() - 1.0, eks.max() + 1.0)
print("pyscf mu:", getattr(mf, "mu", None), "mu0:", getattr(mf, "mu0", None), "recomputed:", mu, flush=True)
print("converged", mf.converged, "E", mf.e_tot, "Fermi level (Ha, eigenvalue zero)", mu, flush=True)
EF = mu * HARTREE2EV
if mode == "bulk":
    pts = [("L", [.5,.5,.5]), ("G", [0,0,0]), ("X", [.5,0,.5]), ("W", [.5,.25,.75]), ("K", [.375,.375,.75]), ("G", [0,0,0])]
    kl, lab = [], []
    for (n0, p0), (n1, p1) in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, 12, endpoint=False): kl.append(np.array(p0)*(1-t)+np.array(p1)*t); lab.append(n0 if t == 0 else "")
    kl.append(np.array(pts[-1][1])); lab.append("G")
    e = np.array(mf.get_bands(cell.get_abs_kpts(np.array(kl)))[0]) * HARTREE2EV - EF
    nb = 8
    with open("out/cu_bulk_bands.csv", "w") as f:
        f.write("k_index,label," + ",".join(f"b{n+1}" for n in range(nb)) + "  (eV relative to the Fermi level)\n")
        for i in range(len(kl)): f.write(f"{i},{lab[i]}," + ",".join(f"{e[i,n]:.4f}" for n in range(nb)) + "\n")
    # d band: bands 2-6 (one s band below, five d bands) ; d-band top at X or L etc
    print(f"RESULT cu bulk: Fermi level {EF:.3f} eV (eigenvalue zero); d-band top (max of band 5 or 6) {e[:,5].max():.2f} eV vs EF; band 1 bottom {e[:,0].min():.2f} eV vs EF, all relative to EF")
else:
    mesh = cell.mesh
    dm = mf.make_rdm1()
    rho = mf._numint.get_rho(cell, dm, mf.grids, kpts)
    # Hartree + local pseudopotential with the G=0 terms dropped, plane-averaged along z
    rhoG = tools.fft(rho, mesh)
    vH = tools.ifft(tools.get_coulG(cell, mesh=mesh) * rhoG, mesh).real
    Gv = cell.get_Gv(mesh); SI = cell.get_SI(mesh=mesh)
    vlG = -np.einsum("ij,ij->j", SI, pseudo.get_vlocG(cell, Gv)); vlG[0] = 0
    vL = tools.ifft(vlG, mesh).real
    v = (vH + vL).reshape(mesh)
    vz = v.mean(axis=(0, 1)) * HARTREE2EV
    zz = np.linspace(0, cell.a[2][2], mesh[2], endpoint=False)
    vac_level = vz[np.argmin(np.abs(zz - 0.0))] if False else np.median(vz[(zz < 3.0) | (zz > cell.a[2][2] - 3.0)])
    np.savetxt("out/cu111_vz.csv", np.c_[zz, vz], header="z_A, plane-averaged Hartree + local PP (eV, G=0 removed)", delimiter=",")
    print(f"RESULT cu111 slab: {NL} layers, vacuum {vac} A, k {km}: Fermi level {EF:.3f} eV, vacuum level {vac_level:.3f} eV, WORK FUNCTION {vac_level-EF:.3f} eV (measured 4.94); vacuum-level spread {vz[(zz<3.0)|(zz>cell.a[2][2]-3.0)].std():.3f} eV")
