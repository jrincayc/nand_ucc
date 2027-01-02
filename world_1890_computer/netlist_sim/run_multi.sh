#!/bin/sh
# usage: run_multi.sh PHASE_US TICKS TAG   consecutive ticks (stride 1) so leftover flux carries from tick to tick; Orthonol 4 cm2, CAP (default 0.02) uF/cm2, REV 11000
env NS_RAM=256 NS_ANALOG=1 NS_ATICKS=$2 NS_ADT=0.2 NS_ASTART=100 NS_ASTRIDE=1 NS_APHASE=$1 NS_AKF=1.486 NS_AKGS=2.12 NS_ASPLIT=${SPLIT:-1} NS_ASIL=1 NS_AN0=${AN0:-56} NS_ACUOX=4 NS_ACUCAP=${CAP:-0.02} NS_ACUREV=${REV:-11000} NS_AMODE=${MODE:-slow} \
 ./target/release/netlist_sim run data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K1.prog.txt k=4 w=8 mem=6 > runs/multi_$3.txt 2>&1
