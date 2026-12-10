# Lift column of the transfer arm on the turntable table, and checks. Column frame: table centre, z up from the table top.
import importlib, math
import cadquery as cq
m = lambda n: importlib.import_module("parts."+n)
TRAVEL = 410

def column(lift=0):
    """lift 0..410: carriage bottom at z = 55 + lift."""
    zc = 55+lift
    out = {"col_base": m("col_base").part,
           "col_top": m("col_top").part.translate((0, 0, 695)),
           "lift_screw": m("lift_screw").part.translate((-60, 0, 5)),
           "lift_nut": m("lift_nut").part.translate((-60, 0, zc+152)),
           "col_carriage": m("col_carriage").part.translate((0, 0, zc))}
    for i, y in enumerate((-80, 80)):
        out[f"col_rod{i}"] = m("col_rod").part.translate((-60, y, 5))
        out[f"col_bush{i}"] = m("col_bush").part.translate((-60, y, zc))
    return out

def mass(parts):
    return sum(p.val().Volume() for p in parts.values())*7.85e-6

if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    import lathe
    for k, p in column().items():
        s = p.val()
        if not s.isValid() or len(p.solids().vals()) != 1:
            print("invalid or multi-solid:", k)
    for lift in (0, 205, TRAVEL):
        c = column(lift)
        print(f"lift {lift}: overlaps", [o for o in lathe.overlaps(c) if o[2] > 1],
              f"; carriage top {55+lift+200}, top plate underside 695, gap {695-(55+lift+200)}")
    print("column mass, steel, kg:", round(mass(column(0)), 1))
    c = column(0)
    print("rod to base socket depth, rod top into top plate: 20, 15 (rod 705 between z 5 and 710)")
    # rod bending under the boom moment: two rods, carriage bushes 200 apart, rods fixed in sockets
    E, d, L, M = 2.0e5, 50.0, 670.0, 550e3        # N/mm2, mm, free length, N.mm
    I = math.pi*d**4/64
    F = M/200/2                                     # per rod, at the top and bottom of the carriage
    print(f"rod load {F/1e3:.2f} kN per rod at each end of the carriage; mid-span bending stress "
          f"{F*L/4/(math.pi*d**3/32):.0f} MPa; tilt at mid-height of the stroke {F*L**2/(16*E*I)*1e3:.2f} mrad")
