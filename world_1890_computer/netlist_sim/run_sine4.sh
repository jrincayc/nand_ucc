#!/bin/sh
# baseline: constant clock pulse (45 units, 28 us phase) on the scaled book core, other corners
T=${1:-2}
B=./target/release/netlist_sim
A="data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K1.prog.txt k=4 w=8 mem=6"
BOOK="NS_AKPHI=1 NS_AN1=31 NS_AN2=6 NS_ANI=8 NS_ASPLIT=1 NS_ASIL=0.347 NS_AL=4.86 NS_AKR=0.111 NS_AN0=45"
run() { name=$1; shift; env NS_RAM=256 NS_ANALOG=1 NS_ATICKS=$T NS_ASTART=100 NS_ASTRIDE=2503 $BOOK "$@" $B run $A > runs/sine4_$name.txt 2>&1; }
run c28_fast NS_AMODE=fast NS_APHASE=28 &
run c28_rand1 NS_AMODE=rand:1 NS_APHASE=28 &
wait
run c28_rand2 NS_AMODE=rand:2 NS_APHASE=28 &
run c14_fast NS_AMODE=fast &
wait
