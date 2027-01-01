#!/bin/sh
# Interface step 1 and 2 (run on the 8-core machine): Cu(111) slab work function first (validates the vacuum-level method against 4.94 eV measured),
# then Cu bulk bands, then the Cu2O (110) slab ionization potential.  Each writes out/<name>.log with a RESULT line.  Run from bands/.
# needs: pip install ase scipy   (ase is used only to build the Cu2O slab; scipy is already a pyscf dependency)
# time each step:  /usr/bin/time -v python3 -u ... 2>&1 | tee out/<name>.log   (wall time and peak memory go in COMPUTE_EFFORT.md)
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-8}
mkdir -p out
python3 -u cu_metal.py slab > out/cu_slab.log 2>&1
KMESH=4 python3 -u cu_metal.py bulk > out/cu_bulk.log 2>&1
NL=2 VAC=12 KMESH=2 python3 -u cu2o_slab.py > out/cu2o_slab.log 2>&1
