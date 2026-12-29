#!/bin/sh
# Layer-2 sweep: whole-CPU analog check on sampled K1 ticks. Usage: ./run_analog_sweep.sh [ticks] ; results in runs/
T=${1:-10}
B=./target/release/netlist_sim
A="data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K1.prog.txt k=4 w=8 mem=6"
run() { name=$1; shift; env NS_RAM=256 NS_ANALOG=1 NS_ATICKS=$T NS_ASTART=100 NS_ASTRIDE=2503 "$@" $B run $A > runs/$name.txt 2>&1 & }
run slow NS_AMODE=slow
run fast NS_AMODE=fast
for s in 1 2 3 4; do run rand_w1_s$s NS_AMODE=rand:$s NS_AW=1; done
for s in 1 2 3; do run rand_w15_s$s NS_AMODE=rand:$s NS_AW=1.5; done
run rand_w2_s1 NS_AMODE=rand:1 NS_AW=2
run sil3_w1_s1 NS_AMODE=rand:1 NS_AW=1 NS_ASIL=3
wait
