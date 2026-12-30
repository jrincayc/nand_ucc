#!/bin/sh
# sequential DFT runs (2 cores), plane-wave FFT density (DF=1 would use density fitting).  Si, Ge: gth-dzvp, 3x3x3 k.
# Pb and Cu have no gth-dzvp, so PbS (3x3x3) and Cu2O (2x2x2) use gth-dzvp-molopt-sr.
# PbS (galena) is simulation only: this is band-structure theory, no build or contact guidance.
KMESH=2 BASIS=gth-dzvp-molopt-sr python3 bands_dft.py cu2o > out/cu2o.log 2>&1
KMESH=3 BASIS=gth-dzvp python3 bands_dft.py ge > out/ge.log 2>&1
KMESH=3 BASIS=gth-dzvp-molopt-sr python3 bands_dft.py pbs > out/pbs.log 2>&1
