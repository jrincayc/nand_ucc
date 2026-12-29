#!/bin/sh
# Closed-loop whole-CPU analog run with the recommended configuration (netlist_sim/ANALOG.md, "Diagnosis and fix"):
# one loop per inhibit winding (NS_ASPLIT), 5 diodes per loop, clock 45 units. Usage: ./run_closed_loop.sh SEED [SPREAD] [TICKS]
S=${1:-1}; W=${2:-1}; T=${3:-8}
NS_ASPLIT=1 NS_ASIL=5 NS_AN0=45 NS_RAM=256 NS_ANALOG=1 NS_ACLOSED=1 NS_ATICKS=$T NS_ASTART=0 NS_AMODE=rand:$S NS_AW=$W \
  ./target/release/netlist_sim run data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K1.prog.txt k=4 w=8 mem=6
