#!/bin/sh
# Orthonol 12.7 um core + 2 cm2 Cu2O disc, one per loop (material_matrix row: z=1, 12/2/3 turns, 4.368 At, phase 56 us, loop 70 uH, 2.7 ohm)
# thr 0.312 At (demo 0.21 -> KF 1.486), Gs 1.075 (demo 0.5075 -> KGS 2.12), flux 4.608 uWb (KPHI 14.4 default), clock 4.368 At = 38.8 units
# usage: run_orthonol.sh PHASE_US [extra env...]; one sampled tick, dt 0.1 us (about 160 s per 28 us phase)
B=./target/release/netlist_sim
A="data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K1.prog.txt k=4 w=8 mem=6"
OR="NS_AKF=1.486 NS_AKGS=2.12 NS_AN0=38.8 NS_ASIL=1 NS_ACUOX=2 NS_ASPLIT=1 NS_AL=70 NS_AKR=1.6"
P=${1:-56}; shift
for m in slow fast rand:1; do
  env NS_RAM=256 NS_ANALOG=1 NS_ATICKS=1 NS_ADT=0.1 NS_ASTART=100 NS_ASTRIDE=2503 NS_APHASE=$P NS_AMODE=$m $OR "$@" $B run $A > runs/orth_p${P}_$(echo $m | tr : _).txt 2>&1 &
done
wait
