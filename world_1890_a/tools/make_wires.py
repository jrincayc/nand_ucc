#!/usr/bin/env python3
"""Writes wires.txt, the wire schedule of World 1890 A's lathe (README step 86).
One line per wire: id gauge(mm) from to length(mm). Lengths are the hand estimates of LATHE_ELECTRICAL.md (5d, 5e, 5f, 5j, 5k)."""
from pathlib import Path
W = []
J = [0]
def w(i, g, a, b, l):
    if b == "junction.strip":
        b = f"junction.s{J[0]:02d}"; J[0] += 1       # studs 0..29 on rail a (x -115 + 10 k), 30..39 on rail b (x 250 + 10 (k - 30)), both at z 288
    W.append(f"{i} {g} {a} {b} {l}")
# 5f: turret tower (strip p = +z, strip n = -z)
for s, bars in (("p", ("arm+", "arm-", "idx_clutch")), ("n", ("clp_clutch", "idx_sense", "clp_sense"))):
    for k, (l, b) in enumerate(zip((240, 215, 190), bars)):
        w(f"tw_{s}{k}", 1.0, f"cx_bar{k}{'_n' if s == 'n' else ''}.end", f"tw_strip_{s}.T{k+1}", l)
for i, (a, b, l) in enumerate((("tw_strip_p.T1", "idx_module.arm+", 60), ("tw_strip_p.T2", "idx_module.arm-", 60),
        ("tw_strip_p.T3", "idx_module.clutch", 60), ("tw_strip_n.T2", "idx_module.pulse", 100),
        ("tw_strip_n.T1", "clp_module.clutch", 100), ("tw_strip_n.T3", "clp_module.pulse", 100),
        ("idx_module.arm+", "clp_module.arm+", 90), ("idx_module.arm-", "clp_module.arm-", 90))):
    w(f"tw_m{i}", 1.0, a, b, l)
# 5j: selector banks (14 conductors, 3.8 m) and two 40 mm jumpers
for lv, bar in ((1, 3), (2, 4), (3, 6), (4, 7)):
    w(f"sel_pg{lv}", 1.0, f"sel_wiper{lv}", f"shoe_bar{bar}", 250)
loads = (("pos1.arm+", "x_module.arm+"), ("pos1.arm-", "x_module.arm-"), ("pos1.clutch", "x_module.clutch"), ("pos1.sense", "x_module.pulse"),
         ("pos2.arm+", "cx_shoe.arm+"), ("pos2.arm-", "cx_shoe.arm-"), ("pos2.clutch", "cx_shoe.idx_clutch"),
         ("pos3.clutch", "cx_shoe.clp_clutch"), ("pos2.sense", "cx_shoe.idx_sense"), ("pos3.sense", "cx_shoe.clp_sense"))
for i, (a, b) in enumerate(loads):
    w(f"sel_ld{i+1}", 1.0, f"sel_bank.{a}", b, 280)
w("sel_jp1", 1.0, "sel_bank.pos2.arm+", "sel_bank.pos3.arm+", 40); w("sel_jp2", 1.0, "sel_bank.pos2.arm-", "sel_bank.pos3.arm-", 40)
# 5j: bed modules to the head-end junction strip, frame earths, home leads, carriage bar feeds
mods = (("sh_a", 400), ("sh_b", 400), ("sh_s", 400), ("crank", 900), ("worm", 900), ("pk", 900), ("hn", 1900))
for m, l in mods:
    for t in ("arm+", "arm-", "clutch", "pulse"):
        w(f"bed_{m}_{t}", 1.0, f"{m}_module.{t}", "junction.strip", l)
    w(f"bed_{m}_earth", 1.0, f"{m}_module.frame", "frame.earth", 300)
for m in ("sh_a", "sh_b", "sh_s", "crank"):
    w(f"home_{m}", 1.0, f"{m}.home_leaf", "junction.strip", 525)
for b in range(1, 9):
    w(f"bar_{b}", 1.0, f"cb_bar{b}.head_end", "junction.strip", 1000)
# 5e, 5k: chuck detent economiser
w("det_24v", 2.0, "ctrl.detent_switch", "detent_coil.supply", 1000)
w("det_N_res", 1.0, "detent_coil.N", "det_resistor.a", 700)
w("det_N_post", 2.0, "detent_coil.N", "ec_post.terminal", 150)
w("det_leaf_coil", 2.0, "ec_leaf.root", "ec_coil.a", 30)
w("det_coil_chassis", 2.0, "ec_coil.b", "chassis.stud", 300)
w("det_res_chassis", 1.0, "det_resistor.b", "chassis.stud", 200)
Path(__file__).resolve().parent.parent.joinpath("wires.txt").write_text("\n".join(W) + "\n")
print(len(W), "wires,", sum(float(x.split()[-1]) for x in W)/1000, "m")
