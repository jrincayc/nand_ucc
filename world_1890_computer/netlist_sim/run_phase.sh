#!/bin/sh
# usage: run_phase.sh PHASE_US DT_US REV_OHMCM2 TAG   (Orthonol, 4 cm2 disc, 0.2 uF/cm2, slow pattern, one tick)
env NS_RAM=256 NS_ANALOG=1 NS_ATICKS=1 NS_ADT=$2 NS_ASTART=100 NS_ASTRIDE=2503 NS_APHASE=$1 NS_AKF=1.486 NS_AKGS=2.12 NS_ASPLIT=1 NS_ASIL=1 NS_AN0=56 NS_ACUOX=4 NS_ACUCAP=${CAP:-0.2} NS_ACUREV=$3 NS_AMODE=slow \
 ./target/release/netlist_sim run data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K1.prog.txt k=4 w=8 mem=6 > runs/ph_$4.txt 2>&1
