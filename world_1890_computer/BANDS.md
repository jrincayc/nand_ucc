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
| Cu2O | 2.17 direct at Gamma | not applicable | **run not finished** (6 atoms with Cu 3d; the first density-fitted run did not finish in 45 minutes and a plane-wave-density run ran out of memory at 2x2x2 k with the larger basis; now gth-szv-molopt-sr, precision 1e-5, 2x2x2 k). Expect PBE to give about 0.5 eV, far below 2.17 | |

What this does and does not tell us about the diodes:
* The band gap sets the scale of a junction's forward knee (Ge about 0.2 V, Si about 0.6 V in practice), but **the knee of a Cu2O/copper rectifier (0.43 V in the model) is a barrier height set by the interface, not by the bulk gap**, and the band structure does not give it. What it does give: the gap, effective masses (mobility, hence the series resistance 1.1 ohm.cm2 used in the model) and which valleys matter.
* PbS: a narrow direct gap with high mobility is why point contacts work at low voltage in the model; this repo gives no build guidance for it, and the calculation is theory only.
* The Cu2O reverse leakage (11,000 ohm.cm2) and the pulse rating are not bulk-band quantities; they depend on the oxide layer, defects and the contact. Those are still the experiment's job.

## Files
`out/si_bands.csv`, `ge_bands.csv`, `pbs_bands.csv`, `cu2o_bands.csv` (DFT, 6 valence plus 6 conduction bands around the gap where available), `si_epm.csv`, `ge_epm.csv` (8 bands), logs. Rerun: `cd bands/epm && cargo build --release && ./target/release/epm si > ../out/si_epm.csv`; `cd bands && KMESH=3 BASIS=gth-dzvp python3 bands_dft.py si`.
