"""Mass, moment and stability totals of the arm and rail car with the real axis module (3.0 kg each) instead of the module box drawn as steel.
Run from cadquery/:  python ../tools/totals.py"""
import sys
sys.path.insert(0, ".")
import arm, stations, car
G, RHO, MOD_KG = 9.81, 7.85e-6, 3.0
ROT_STAT = ("arm_base", "arm_slide", "arm_screw", "arm_deck", "arm_ring", "arm_pin", "pin", "pin_ins", "turn_", "tt_", "mod_latch", "dock_")

def is_module(k):
    return k.endswith(("module", "mod_lift", "mod_latch"))

def masses(parts):
    """{key: (kg, centre x in mm)} with every module box replaced by MOD_KG."""
    out = {}
    for k, p in parts.items():
        v = p.val()
        kg = MOD_KG if is_module(k) else v.Volume()*RHO
        out[k] = (kg, v.Center().x)
    return out

def case(label, ext, payload, tool_var, edge):
    a = stations.arm_dock(0, 0, ext)
    t = arm.tool(0, ext, 0, tool_var, 0, edge)
    z0 = 0
    parts = dict(a)
    for k, p in t.items():
        parts["tool_"+k] = p.translate((0, 0, stations.m("seat_pad").make(*stations.m("seat_pad").variants["dock"]).val().BoundingBox().zmax+91.5+stations.DRUM))
    ms = masses(parts)
    n_mod = sum(1 for k in ms if is_module(k))
    W = sum(v[0] for v in ms.values())
    own = sum(v[0]*G*v[1] for k, v in ms.items() if not k.startswith(ROT_STAT[:6]) or True)/1e3     # N.m about the table axis
    R = arm.reach(ext)
    pl = payload*G*R/1e3
    return W, n_mod, own, pl, R

if __name__ == "__main__":
    print("module boxes counted at", MOD_KG, "kg; steel density 7.85 g/cm3")
    cases = [("station pick-up, gripper, 44 kg", 110, 44, "bar", 100), ("disc at the chuck, gripper, 37.5 kg", 220, 37.5, "disc", 100),
             ("full reach, gripper, 50 kg", arm.EXT, 50, "bar", 100)]
    res = []
    for lab, ext, pay, var, edge in cases:
        W, nm, own, pl, R = case(lab, ext, pay, var, edge)
        M = own+pl
        stud = M/0.15/1e3-W*G/1e3                           # kN: moment / 150 mm lever minus the arm weight (kN)
        res.append((lab, W, nm, own, pl, M, stud))
        print(f"{lab}: arm {W:.0f} kg ({nm} modules), own moment {own:.0f} N.m, payload {pl:.0f} N.m at R {R}, total {M:.0f} N.m, stud tension {stud:.2f} kN, latch torque {stud*0.887:.2f} N.m")
    c = car.car()
    dock = stations.dock()
    cm = masses({**{"car_"+k: v for k, v in c.items()}, **{"dock_"+k: v for k, v in dock.items()}})
    Wc = sum(v[0] for v in cm.values())
    print(f"car + dock plate + track conductor etc: {Wc:.0f} kg ({sum(1 for k in cm if is_module(k))} module)")
    for lab, W, nm, own, pl, M, stud in res:
        tot = (W+Wc)*G/1e3                                # kN on the rails
        rest = tot*0.39                                   # kN.m about a rail (gauge 780)
        print(f"{lab}: rails carry {tot:.2f} kN, restoring {rest:.2f} kN.m, overturning {M/1e3:.2f} kN.m, factor {rest/(M/1e3):.2f}")
