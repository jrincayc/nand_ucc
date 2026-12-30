#!/bin/sh
# Writes the physical netlist of the in-tick CPU (R5 memory read, one register cell per register, readers in a tree) for cad/cpu/gen_cpu.py.
# Same configuration as cell_count.py "readers per cell <= 99" (4,914 cores all-in at T = 50). Usage: ./dump_cpu.sh [out] [netlist base] [mem]
out=${1:-/tmp/cpu_phys.txt}; B=${2:-data/hackvn_flags}; mem=${3:-17}
NS_COPIES_OUT=/tmp/copies_d.txt NS_CELL=2 ./target/release/netlist_sim run $B.netlist.txt $B.iface.txt data/K3.prog.txt k=4 w=8 mem=$mem > /dev/null 2>&1
python3 - <<'PY'
import math
rows=[tuple(int(x) for x in l.split()) for l in open('/tmp/copies_d.txt')]
open('/tmp/srclvl_d.txt','w').write('\n'.join(str(1+(math.ceil(math.log2(c)) if c>1 else 0)) for c,cl in rows))
PY
NS_PHYS_OUT=$out NS_SRCLVL_FILE=/tmp/srclvl_d.txt NS_CELL=2 ./target/release/netlist_sim run $B.netlist.txt $B.iface.txt data/K3.prog.txt k=4 w=8 mem=$mem 2>&1 | grep -E "physical|T = |PASS|FAIL"
