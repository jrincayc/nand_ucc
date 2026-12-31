# Band structures of the proposed semiconductors (2026-12-30)

Question (Joshua): can we calculate the real electronic band structure of the semiconductors we propose? Yes, at two levels. Files: `bands/epm/` (Rust, no dependencies), `bands/bands_dft.py` (Python, pyscf: the compelling exception to the Rust rule, since a periodic DFT code is not something to write here), `bands/run_all.sh`, results in `bands/out/*.csv` (energies in eV relative to the valence band top) and `*.log`.

## Methods
* **Empirical pseudopotential (Si, Ge)**: Cohen and Bergstresser local form factors, plane waves (113 and 169 of them agree to 0.005 eV), cyclic-Jacobi diagonaliser, about a second per material. Fitted to experiment, so it reproduces the known band energies, not a prediction.
* **DFT (Si, Ge, PbS, Cu2O)**: pyscf periodic Kohn-Sham, PBE functional, GTH pseudopotentials, Gaussian basis (gth-dzvp for Si and Ge; Pb and Cu have no gth-dzvp, so PbS and Cu2O use gth-dzvp-molopt-sr), plane-wave FFT density (density fitting gave 0.58 instead of 0.59 for Si), 3x3x3 k mesh (2x2x2 for Cu2O), bands along L-G-X-W-K-G (fcc) or G-X-M-G-R-X (cubic). **PBE is known to underestimate gaps (Ge nearly closes) and there is no spin-orbit coupling, which matters for Ge and strongly for PbS.** A true prediction would need a hybrid functional or GW; the gaps below are what PBE gives, not what the material has.

## Results (eV)
| material | measured gap (room temp.) | EPM | PBE (this run) | where the minimum is (PBE) |
|---|---|---|---|---|
| Si | 1.12 indirect | 0.83 indirect; CBM at 0.855 of Gamma-X (measured about 0.85); G15c 3.42 (measured 3.4); valence bottom -12.6 (measured -12.5) | 0.59 indirect; CBM at 0.83 of Gamma-X | Delta line, valence top Gamma |
| Ge | 0.66 indirect (L), 0.80 direct (Gamma) | 0.95 at L, 1.22 at Gamma; CBM at L as measured but the gap is 0.3 eV too large | 0.06 (CBM at Gamma: wrong ordering, the well-known PBE failure for Ge) | |
| PbS (galena, simulation only) | 0.41 direct at L | not done (needs non-local and spin-orbit terms) | 0.38 direct at L (agreement with 0.41 is partly luck: PBE underestimates and spin-orbit lowers the gap) | L |
| Cu2O | 2.17 direct at Gamma | not applicable | **0.46 direct at Gamma** (gth-dzvp-molopt-sr basis, 3x3x3 k, SCF energy -224.5128 Ha; run by Joshua; his command had a typo, so the file he named k2 is this 3x3x3 run). The minimal-basis (gth-szv-molopt-sr, 2x2x2) run gave 1.02 eV, so most of that value was basis error. The 0.46 eV is the PBE underestimate of the measured gap by about 1.7 eV. | Gamma (valence top and conduction bottom) |

What this does and does not tell us about the diodes:
* The band gap sets the scale of a junction's forward knee (Ge about 0.2 V, Si about 0.6 V in practice), but **the knee of a Cu2O/copper rectifier (0.43 V in the model) is a barrier height set by the interface, not by the bulk gap**, and the band structure does not give it. What it does give: the gap, effective masses (mobility, hence the series resistance 1.1 ohm.cm2 used in the model) and which valleys matter.
* PbS: a narrow direct gap with high mobility is why point contacts work at low voltage in the model; this repo gives no build guidance for it, and the calculation is theory only.
* The Cu2O reverse leakage (11,000 ohm.cm2) and the pulse rating are not bulk-band quantities; they depend on the oxide layer, defects and the contact. Those are still the experiment's job.

## Files
`out/si_bands.csv`, `ge_bands.csv`, `pbs_bands.csv`, `cu2o_bands.csv` (DFT, 6 valence plus 6 conduction bands around the gap where available), `si_epm.csv`, `ge_epm.csv` (8 bands), logs. Rerun: `cd bands/epm && cargo build --release && ./target/release/epm si > ../out/si_epm.csv`; `cd bands && KMESH=3 BASIS=gth-dzvp python3 bands_dft.py si`.


## Cu2O convergence
szv, 2x2x2: 1.02 eV. dzvp, 3x3x3: 0.46 eV (file names `cu2o_dzvp_k3*`; in the repository the same data is still committed as `cu2o_dzvp_k2*` until renamed). Not yet run: dzvp at 2x2x2 (k-mesh convergence), a larger basis (tzvp), a hybrid functional. PBE gives 0.46 against 2.17 measured; this is the expected size of the PBE error for this oxide, not an error in the run. Band structure still would not give the junction knee, leakage or pulse rating.

## Interface step (2026-12-30): copper work function and Cu2O ionization potential
Question (Joshua): can the interface be computed from the band structure of the other material (copper)? Partly: bulk bands alone cannot give the alignment (the surface dipole is missing), so the plan is two slab calculations and a Schottky-Mott estimate.
* `bands/cu_metal.py slab`: Cu(111), 5 layers, 12 A vacuum, PBE, Gaussian smearing; work function = vacuum level (plane-averaged Hartree plus local pseudopotential with G=0 removed, the zero of pyscf's eigenvalues) minus the Fermi level. **Check: it must give about 4.9 eV (measured 4.94); if it does not, the vacuum-level construction is wrong and nothing downstream counts.** `cu_metal.py bulk`: Cu bands relative to the Fermi level (d-band top, s-band bottom).
* `bands/cu2o_slab.py`: Cu2O (110), 2 layers (8 Cu + 4 O, stoichiometric as built by ase; the surface termination is an assumption), ionization potential = vacuum level minus VBM. Not run, not validated.
* Estimate: hole barrier of an ideal p-type Cu2O/Cu contact = IP(Cu2O) - work function(Cu). Compare with the knee of 0.43 V in `cuox.rs`. It is an ideal Schottky-Mott number: no interface states, no Fermi-level pinning, no graded oxide. Expect it to be good to a few tenths of an eV at best, about the size of the knee.
* Status: **none of the three has produced a result.** On the 2-core build machine the copper bulk run did not finish in 17 minutes (4x4x4 k mesh, Cu with 11 valence electrons, 1e-6 precision), so all three are meant for your 8-core machine: `cd bands && ./run_interface.sh`. The copper slab runs first, so the validation comes before the Cu2O number.
* Heavier next step (not scripted): an explicit Cu(111)/Cu2O(111) interface supercell, 100 or more atoms.
