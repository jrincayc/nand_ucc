# Computing effort of the calculations in this project (2026-12-31)

Why this file exists (Joshua, 2026-12-31): (1) someone replicating the work should know how much machine time it needs; (2) the design debate "store the needed information, determine it by experiment, or compute it on the in-world computer" depends on what the calculations cost. Rule for later work: add a row whenever a run takes more than a minute or more than 1 GiB. Times are wall clock on the stated machine; "not timed" means I did not measure it.

## Measured or observed
| calculation | machine | wall time | memory | note |
|---|---|---|---|---|
| EPM band structure Si or Ge (Rust, 113 to 169 plane waves, 145 k-points) | 2 cores | about 1 s | under 10 MB | dependency-free Rust |
| Si DFT, PBE, gth-dzvp, 3x3x3 k, plane-wave FFT density | 2 cores, 7 GB | 54 s | not measured | density fitting instead: about 10 min |
| Ge DFT, same settings | 2 cores | a few minutes (not timed) | not measured | |
| PbS DFT, gth-dzvp-molopt-sr, 3x3x3 k | 2 cores | about 7 min | not measured | |
| Cu2O DFT, gth-szv-molopt-sr, 2x2x2 k, precision 1e-5 | Joshua's 8-core machine | about 22 min (170 CPU-minutes) | 3.5 GB | 2 cores here did not finish in 30 min |
| Cu2O DFT, gth-dzvp-molopt-sr, 3x3x3 k, precision 1e-6 | Joshua's 8-core, 32 GB machine (Fedora, /usr/bin/time -v) | 4 h 20 min 42 s wall; 760 % CPU; 110,532 s user + 8,350 s system (about 33 CPU-hours) | 7.0 GB peak resident (7,034,756 kB) | gap 0.46 eV; no swapping. On 2 cores this would take about 17 h wall and needs the same 7 GB. |
| Cu2O DFT, density fitting, gth-dzvp-molopt-sr, 2x2x2 k | 2 cores | did not finish in 45 min | about 2 to 3 GB | stopped |
| Cu bulk DFT, 4x4x4 k, gth-dzvp-molopt-sr, 1e-6 | 2 cores | did not finish in 17 min | 3.9 GB | stopped; Cu has 11 valence electrons |
| whole-CPU analog run, one sampled K1 tick, 28 us phase, dt 0.1 us (netlist_sim) | 1 core | 160 s | not measured | one tick of 26,475 |
| the same with 4 corners at once, disc capacitance 80 nF | 2 cores | about 25 min for 6 runs | not measured | |
| the same with 0.2 uF/cm2 (stiffer) | 2 cores | about 35 min for 4 runs | not measured | |
| full digital netlist run, K1 (26,475 ticks, 3,610 cores) | 1 core | seconds | small | |
| CPU placer, 3,000,000 annealing moves | 1 core | minutes (not timed) | small | |
Not yet measured: material matrix full search, tape and shop-loop simulations, copper slab and Cu2O slab (running on Joshua's machine).

## What this means for the in-world computer
The in-world CPU runs about 250 instructions per second (MEMORY_LATENCY.md) with 256 bytes of RAM. Order-of-magnitude comparison for the 170 CPU-minute Cu2O run (assumptions, all rough): a 2026 core delivers about 3e9 useful floating-point operations per second, so the run is about 3e13 operations; a floating-point operation on this 8 or 16-bit machine costs about 100 instructions in software; so the in-world machine needs 3e15 instructions, which is 1e13 seconds, **roughly 400,000 years**, and its 256 bytes of RAM against 3.5 GB is a factor of about 1e7. The EPM run (1 s, 10 MB) is about 1e9 operations, so on the in-world machine about 1e11 seconds, roughly 3,000 years, with the same memory problem. The analog whole-CPU run (160 s) is far outside it.
Conclusion for the debate: simulations of this size cannot be run on any plausible 1890s-built computer; the practical routes are stored results (tables, such as the band energies and diode parameters) and experiment. The computer is for control (the shop loop, about 70 to 170 instructions per command), not for the design calculations that produced it.

| Orthonol whole-CPU analog run, 4 cm2 discs, 0.2 uF/cm2 and reverse 1,100 ohm.cm2 (NS_ACUREV), 4 runs on 2 cores | not finished after 2 h 18 min wall (about 70 CPU-min each; stopped) | <10 MB | The same four runs with reverse 11,000 ohm.cm2 took about 35 min, so the stiffer leakage slowed the solver by more than 4x. Result for this case: none. |

| Orthonol analog, one tick, slow pattern, 1 run per core, dt 0.2 us | phase 28 us: 25 min; 56 us: 42 min; 112 us: 84 min | <10 MB | Run time scales with phase length, not with dt (dt 0.1 vs 0.2 changed time by 3%). |

| Orthonol multi-tick analog (run_multi.sh), 2 runs on 2 cores | 14 us x 4 ticks: 24 min; 28 us x 3 ticks: 23.5 min | <10 MB | Cost depends on the digital run time, not strongly on ticks or phase here. |

| Orthonol multi-tick analog, longer phases | 56 us x 4 ticks: 76 min; 112 us x 3 ticks: 66 min (2 runs in parallel on 2 cores) | <10 MB | |

| Orthonol multi-tick analog at 56 us, 3 ticks, 2 runs in parallel | fast 48 min, random1 52 min | <10 MB | at 28 us: 24-28 min |
| Orthonol 28 µs x3 ticks, random1/fast, L35, cap 0.005 or 0.02 | 21-29 min each, 2 in parallel on 2 cores | small |
