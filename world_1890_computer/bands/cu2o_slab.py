"""Cu2O (110) slab: ionization potential (valence band top relative to vacuum) with pyscf PBE, for a Schottky-Mott estimate against copper (cu_metal.py slab).
UNTESTED SCRIPT: written but not run (it needs more memory and cores than the build machine has; Joshua's 8-core, 32 GB machine is the target).
Usage: NL=2 VAC=12 KMESH=2 BASIS=gth-dzvp-molopt-sr python3 -u cu2o_slab.py
NL = number of cubic-cell layers along [110] (each layer 6 atoms per surface cell a x a*sqrt(2) / 2 ... ase decides); check the printed composition is Cu2O (2:1)
and the slab symmetric before trusting the number.  Ionization potential = vacuum level - VBM, vacuum level as in cu_metal.py (G=0 removed, plane-averaged).
PBE gap error does not shift the IP much (about a few tenths of an eV is typical), but the surface termination does: the (110) choice here is an assumption."""
import os, sys, numpy as np
from ase.spacegroup import crystal
from ase.build import surface
from pyscf.pbc import gto, dft, tools
from pyscf.pbc.gto import pseudo
from pyscf.data.nist import HARTREE2EV
a = 4.2696
bulk = crystal(["O", "Cu"], basis=[(0, 0, 0), (.25, .25, .25)], spacegroup=224, cellpar=[a, a, a, 90, 90, 90], primitive_cell=False)
NL = int(os.environ.get("NL", "2")); vac = float(os.environ.get("VAC", "12")); km = int(os.environ.get("KMESH", "2"))
slab = surface(bulk, (1, 1, 0), NL, vacuum=vac / 2); slab.center(axis=2)
syms = slab.get_chemical_symbols(); print("slab composition", {s: syms.count(s) for s in set(syms)}, "cell", slab.cell.lengths())
cell = gto.Cell(); cell.unit = "A"; cell.a = np.array(slab.cell); cell.atom = [(s, tuple(p)) for s, p in zip(syms, slab.positions)]
cell.basis = os.environ.get("BASIS", "gth-dzvp-molopt-sr"); cell.pseudo = "gth-pbe"; cell.verbose = 3
cell.precision = float(os.environ.get("PREC", "1e-6")); cell.build()
kpts = cell.make_kpts([km, km, 1]); mf = dft.KRKS(cell, kpts); mf.xc = "pbe"; mf.conv_tol = 1e-7; mf.max_cycle = 80; mf.kernel()
print("converged", mf.converged, flush=True)
nocc = cell.nelectron // 2
vbm = max(e[nocc - 1] for e in mf.mo_energy_kpts) * HARTREE2EV; cbm = min(e[nocc] for e in mf.mo_energy_kpts) * HARTREE2EV
mesh = cell.mesh; rho = mf._numint.get_rho(cell, mf.make_rdm1(), mf.grids, kpts)
vH = tools.ifft(tools.get_coulG(cell, mesh=mesh) * tools.fft(rho, mesh), mesh).real
Gv = cell.get_Gv(mesh); vlG = -np.einsum("ij,ij->j", cell.get_SI(mesh=mesh), pseudo.get_vlocG(cell, Gv)); vlG[0] = 0
v = (vH + tools.ifft(vlG, mesh).real).reshape(mesh); vz = v.mean(axis=(0, 1)) * HARTREE2EV
zz = np.linspace(0, cell.a[2][2], mesh[2], endpoint=False); mask = (zz < 3.0) | (zz > cell.a[2][2] - 3.0)
vacl = np.median(vz[mask]); np.savetxt("out/cu2o_slab_vz.csv", np.c_[zz, vz], delimiter=",", header="z_A, potential eV")
print(f"RESULT cu2o slab: VBM {vbm:.3f}, CBM {cbm:.3f} (eigenvalue zero), vacuum level {vacl:.3f} (spread {vz[mask].std():.3f}); IONIZATION POTENTIAL {vacl-vbm:.3f} eV, slab gap {cbm-vbm:.3f} eV")
