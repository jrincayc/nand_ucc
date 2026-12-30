#!/bin/sh
# Long-loop sensitivity of the whole-CPU analog run (ANALOG.md final configuration: one loop per inhibit winding, 45-unit clock, 5 diodes).
# The CAD placement (cad/cpu) has loops up to about 1 m; wire adds about 1.3 ohm and 1 uH per metre. NS_AKR scales the loop resistance (default 1.6 = 2.8 ohm):
# 3.0 is 5.3 ohm, a bound for EVERY loop being as long as the worst one (+2.5 ohm = about 2 m). NS_AL is the loop inductance in uH (default 70).
# Usage: ./run_longloop.sh [ticks]   results in runs/longloop_*.txt
T=${1:-8}
B=./target/release/netlist_sim
A="data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K1.prog.txt k=4 w=8 mem=6"
run() { name=$1; shift; env NS_RAM=256 NS_ANALOG=1 NS_ATICKS=$T NS_ASTART=100 NS_ASTRIDE=2503 NS_ASPLIT=1 NS_AN0=45 NS_ASIL=5 "$@" $B run $A > runs/longloop_$name.txt 2>&1; }
run base_slow NS_AMODE=slow &
run kr30_slow NS_AMODE=slow NS_AKR=3.0 &
wait
run kr30_fast NS_AMODE=fast NS_AKR=3.0 &
run kr30_l75_s1 NS_AMODE=rand:1 NS_AKR=3.0 NS_AL=75 &
wait
run kr30_s2 NS_AMODE=rand:2 NS_AKR=3.0 &
run kr45_slow NS_AMODE=slow NS_AKR=4.5 &
wait
