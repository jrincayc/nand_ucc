#!/bin/sh
# Register cells (rung 1 cell: O, R, Q) and strobe trees counted around the MDR CPU. Steps: baseline run writes the readers per register;
# depth = ceil(log2 copies) levels of reader tree below Q; second run uses those source levels, NS_CELL=2 write latency.
# Usage: ./run_cells.sh [mem]
mem=${1:-17}
B="data/hackvn_mdr_gate"
NS_COPIES_OUT=/tmp/copies.txt NS_CELL=2 NS_STROBE_T=28 ./target/release/netlist_sim run $B.netlist.txt $B.iface.txt data/K3.prog.txt k=4 w=8 mem=$mem > /tmp/base.txt 2>&1
python3 - <<'PY'
import math
c=[int(x) for x in open('/tmp/copies.txt').read().split()]
open('/tmp/srclvl.txt','w').write('\n'.join(str(0 if x<=1 else math.ceil(math.log2(x))) for x in c))
PY
for T in 28 30 32; do
  echo "== strobe T $T"
  NS_SRCLVL_FILE=/tmp/srclvl.txt NS_CELL=2 NS_STROBE_T=$T ./target/release/netlist_sim run $B.netlist.txt $B.iface.txt data/K3.prog.txt k=4 w=8 mem=$mem 2>&1 | grep -E "physical|T = |level 1|level 2|level 3|readers|PASS|FAIL"
done
