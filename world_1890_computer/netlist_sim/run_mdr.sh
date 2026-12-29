#!/bin/sh
# Memory data register (MDR) with wait ticks: all kernels, three wait rules. Build with NS_R0=1 (read data enters at level 0).
# Rules: always (a wait tick before every tick), cmp (wait unless the address equals the MDR tag and nothing was written),
# pred (wait in one-hot states st1, st2, st8, st16, and in st4 when ir[12] = 1; read from state alone).
for M in always cmp pred; do
  echo "== NS_MDR=$M"
  for K in K1 K2 K3 K4 K5fast; do
    NS_MDR=$M NS_R0=1 ./target/release/netlist_sim run data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/$K.prog.txt k=4 w=8 2>&1 | grep -E "MDR mode|PASS|FAIL"
  done
done
echo "== in-tick memory (no MDR), CPU size by memory latency"
for m in 10 14 18 23; do
  echo "mem=$m"; ./target/release/netlist_sim run data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K3.prog.txt k=4 w=8 mem=$m 2>&1 | grep -E "physical netlist|T = "
done
echo "== MDR CPU (read data at level 0)"
NS_R0=1 ./target/release/netlist_sim run data/hackvn_flags.netlist.txt data/hackvn_flags.iface.txt data/K3.prog.txt k=4 w=8 2>&1 | grep -E "physical netlist|T = "
