#!/bin/bash
# usage: rom_scan.sh name diode imax leak
cd "$(dirname "$0")"
S="k=16 fw=3.4126 n1=9 n2=15 dw=6.2369 rb=3.27 lb=10.61"
ROM_IMAX=$3 ROM_LEAK=$4 timeout 3400 ./target/release/sdloop chain rom $S diode=$2 search > rom_out/$1.txt 2>&1
