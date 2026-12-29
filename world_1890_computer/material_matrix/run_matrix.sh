#!/bin/sh
# Full matrix: every core in params/cores.csv against every diode in params/diodes.csv (about 1-2 hours on 2 cores).
# Output: results/matrix.csv and results/run.log. Edit the CSV files to try other parameters (e.g. measured ones).
cd "$(dirname "$0")" && cargo build --release 2>&1 | tail -1 && MM_VERBOSE=1 ./target/release/material_matrix "$@" 2> results/run.log
