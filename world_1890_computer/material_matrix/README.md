# material_matrix

Rung 0 and rung 1 of the demo simulated for every pair of core material (`params/cores.csv`) and diode type
(`params/diodes.csv`). Dependency-free Rust (`src/main.rs`); Python only for tables and drawings.
Read `MATERIAL_MATRIX.md` first (method, all parameters, results, limits). Re-run with measured parameters by editing the CSV files.

| file | what |
|---|---|
| `MATERIAL_MATRIX.md` | summary: parameters, matrix, designs, findings, limits |
| `params/cores.csv`, `params/diodes.csv` | the simulation parameters (edit to try measured values); `cores_D.csv` = the cores re-run with energy-matched loops; `*_probe.csv` = side probes |
| `src/main.rs` | simulator and search |
| `results/matrix.csv` | merged result per pair (status, design, margins, peak current); `results/run*/` raw runs and logs |
| `results/tables.md` | tables generated from the CSV files |
| `schematics/` | SVG and wiring list of rung 0 and rung 1 for every pair with a design; `INDEX.md` lists them and "None found" |
| `run_matrix.sh`, `merge.py`, `make_tables.py`, `draw_schematics.py`, `build_doc.py` | pipeline |

Galena is a simulation-only entry (lead compound); nothing here gives build or contact guidance for it.
