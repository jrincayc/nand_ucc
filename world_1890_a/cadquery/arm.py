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

EXT = 320          # boom stroke

def boom(lift=0, ext=0):
    """boom, ram and wrist in the column frame. Boom frame: x from the carriage face (x_col = x_b - 20), axis on the carriage mid-height."""
    zc = 55+lift+100
    mv = lambda p, x=0, y=0, z=0: p.translate((x-20, y, zc+z))
    xr = 60+ext                               # ram rear end, boom frame
    xa = xr+490                               # wrist arm rear face (ram head front face)
    bush = m("col_bush"); screw = m("lift_screw"); nut = m("lift_nut")
    out = {"boom_flange": mv(m("boom_flange").part),
           "boom_tube": mv(m("boom_tube").part),
           "boom_bush": mv(bush.make(*bush.variants["boom"]).rotate((0, 0, 0), (0, 1, 0), -90), 530),
           "boom_screw": mv(screw.make(*screw.variants["boom"]).rotate((0, 0, 0), (0, 1, 0), 90)),
           "ram_tube": mv(m("ram_tube").part, xr),
           "ram_foot": mv(m("ram_foot").part, xr),
           "ram_bush": mv(bush.make(*bush.variants["ram"]).rotate((0, 0, 0), (0, 1, 0), -90), xr+60),
           "ram_nut": mv(nut.part.rotate((0, 0, 0), (0, 1, 0), -90), xr+48),
           "ram_head": mv(m("ram_head").part, xa-20),
           "wrist_arm": mv(m("wrist_arm").part, xa),
           "wrist_bush": mv(bush.make(*bush.variants["wrist"]), xa+80, 0, -240),
           "wrist_pin": mv(m("wrist_pin").part, xa+80, 0, -255),
           "wrist_head": mv(m("wrist_head").part, xa+80, 0, -285)}
    return out

def reach(ext):
    """radial position of the wrist roll axis from the table axis."""
    return 610+ext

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
    print()
    for lift, ext in ((0, 0), (0, EXT), (205, 160), (TRAVEL, 0), (TRAVEL, EXT)):
        full = dict(column(lift)); full.update(boom(lift, ext))
        ov = [o for o in lathe.overlaps(full) if o[2] > 1]
        bad = [k for k, p in full.items() if not p.val().isValid() or len(p.solids().vals()) != 1]
        zc = 55+lift+100
        print(f"lift {lift} ext {ext}: reach {reach(ext)}, wrist head underside {zc-285} above the table top, overlaps {ov}, bad {bad}")
    full = dict(column(0)); full.update(boom(0, EXT))
    mt = mass(full)
    mom = sum(p.val().Volume()*7.85e-6*9.81*p.val().Center().x for p in full.values())/1e3   # N.m about the table axis (x in column frame)
    print(f"column plus boom {mt:.1f} kg; moment of their own weight about the axis at full extension {mom:.0f} N.m "
          f"(negative = towards the boom side if the sign is positive forward)")
    pl = 50*9.81*reach(EXT)/1e3
    print(f"payload 50 kg at {reach(EXT)}: {pl:.0f} N.m; total about the axis {mom+pl:.0f} N.m")
    E, d, L, M = 2.0e5, 50.0, 670.0, 550e3        # N/mm2, mm, free length, N.mm
    I = math.pi*d**4/64
    F = M/200/2                                     # per rod, at the top and bottom of the carriage
    print(f"rod load {F/1e3:.2f} kN per rod at each end of the carriage; mid-span bending stress "
          f"{F*L/4/(math.pi*d**3/32):.0f} MPa; tilt at mid-height of the stroke {F*L**2/(16*E*I)*1e3:.2f} mrad")
