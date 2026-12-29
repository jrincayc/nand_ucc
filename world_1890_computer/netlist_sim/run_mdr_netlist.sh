#!/bin/sh
# MDR and register hold built into the netlist (add_mdr.py). HOLD=1: hold muxes in every register bit (logic hold);
# HOLD=0 with NS_GATED=1: the 57 CPU registers are not strobed in a wait tick (gated strobes). mem = memory latency in levels
# (14 = ROM R2, 17 = R5 rope).
for H in 1 0; do
  HOLD=$H python3 add_mdr.py > /dev/null
  cp data/hackvn_mdr.netlist.txt data/hackvn_mdr_h$H.netlist.txt; cp data/hackvn_mdr.iface.txt data/hackvn_mdr_h$H.iface.txt
  for mem in 14 17; do
    echo "== HOLD=$H mem=$mem"
    for K in K1 K2 K3 K4 K5fast; do
      if [ $H = 0 ]; then G=1; else G=; fi
      NS_GATED=$G ./target/release/netlist_sim run data/hackvn_mdr_h$H.netlist.txt data/hackvn_mdr_h$H.iface.txt data/$K.prog.txt k=4 w=8 mem=$mem 2>&1 | grep -E "physical|T = |netlist MDR|PASS|FAIL"
    done | awk '!/physical|T = / || !s[$0]++'
  done
done
# Strobe gate as real cores (add_mdr.py GATE=1): inputs sa, sb (strobe pulses at levels 15 and 25), cores W16 = sa and not hold,
# W26 = sb and not hold; a register is written only if the gate core of its strobe level passes.
HOLD=0 GATE=1 python3 add_mdr.py > /dev/null
cp data/hackvn_mdr.netlist.txt data/hackvn_mdr_gate.netlist.txt; cp data/hackvn_mdr.iface.txt data/hackvn_mdr_gate.iface.txt
for mem in 14 17; do
  echo "== GATE=1 mem=$mem"
  for K in K1 K2 K3 K4 K5fast; do
    ./target/release/netlist_sim run data/hackvn_mdr_gate.netlist.txt data/hackvn_mdr_gate.iface.txt data/$K.prog.txt k=4 w=8 mem=$mem 2>&1 | grep -E "physical|T = |level 16|level 26|netlist MDR|PASS|FAIL"
  done | awk '!/physical|T = |level 16|level 26/ || !s[$0]++'
done
