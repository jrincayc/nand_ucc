#!/bin/sh
# Whole-CPU analog run with the sine clock drive (CLOCK.md, sinedrv). Book-size cores and turns (NS_AKPHI=1, 31/6/8 turns), one loop per inhibit winding.
# Usage: ./run_sine.sh [ticks]   results: runs/sine_*.txt
T=${1:-4}
B=./target/release/netlist_sim
A="data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K1.prog.txt k=4 w=8 mem=6"
# book core (0.32 uWb) with the loop scaled as DEMO.md describes: R, L and the diode drop 14.4 times lower (the 1890 diode must drop about 0.24 V at the loop current)
BOOK="NS_AKPHI=1 NS_AN1=31 NS_AN2=6 NS_ANI=8 NS_ASPLIT=1 NS_ASIL=0.347 NS_AL=4.86 NS_AKR=0.111 NS_AN0=45"
run() { name=$1; shift; env NS_RAM=256 NS_ANALOG=1 NS_ATICKS=$T NS_ASTART=100 NS_ASTRIDE=2503 $BOOK "$@" $B run $A > runs/sine3_$name.txt 2>&1; }
run v60_slow NS_AMODE=slow NS_ASINE=1 NS_ASV=60 &
run v60_fast NS_AMODE=fast NS_ASINE=1 NS_ASV=60 &
wait
run v60_rand1 NS_AMODE=rand:1 NS_ASINE=1 NS_ASV=60 &
run v60_rand2 NS_AMODE=rand:2 NS_ASINE=1 NS_ASV=60 &
wait
run v54_fast NS_AMODE=fast NS_ASINE=1 NS_ASV=54 &
run v66_slow NS_AMODE=slow NS_ASINE=1 NS_ASV=66 &
wait
