# World_1890-A computer

The controller for the World_1890-A replicator (TECH_GAPS.md items G1, G2, G16, G17).
Technology rule: nothing newer than 1975, built from 1890s stock and processes.

- BRAINSTORM.md : options for logic, diodes, cores, clock power, memory and verification.
- MATERIALS_1890.md : what is available, processes needed, external storage.
- MEYERHOFF_NOTES.md : unverified notes from the 1960 book.

Status (2026-12-15): discussion only. Nothing is designed yet; one book circuit is partly simulated.

## Code
Compiled code in this project is Rust, dependency-free where possible, unless
there is a compelling reason otherwise.

* `sim/` -- ONE-transfer tolerance study of the book's single-diode loop
  (`cargo run --release`). See TOLERANCES.md.

See MODEL.md for the equations and RECTIFIERS.md for copper oxide data.
See GATES.md for the chain search and the first logic gate.
