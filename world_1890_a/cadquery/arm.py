# Lift column of the transfer arm on the turntable table, and checks. Column frame: table centre, z up from the table top.
import importlib, math
import cadquery as cq
m = lambda n: importlib.import_module("parts."+n)
TRAVEL = 500

def column(lift=0):
    """lift 0..500: carriage bottom at z = 55 + lift."""
    zc = 55+lift
    out = {"col_base": m("col_base").part,
           "col_top": m("col_top").part.translate((0, 0, 785)),
           "lift_screw": m("lift_screw").part.translate((-60, 0, 5)),
           "lift_nut": m("lift_nut").part.translate((-60, 0, zc+152)),
           "col_carriage": m("col_carriage").part.translate((0, 0, zc))}
    c = lambda n, v=None: (m(n).make(*m(n).variants[v]) if v else m(n).part)
    out["cond_back"] = c("cond_back").translate((-80, 170, 10))
    out["cond_strip"] = c("cond_strip", "column").translate((-79.5, 162, 30))
    for k, xc in enumerate((-72, -63, -54, -45)):
        out[f"cond_bar{k}"] = c("cond_bar", "column").translate((xc, 162, 35))
    out["cond_bracket0"] = c("cond_bracket", "bottom").translate((-110, 110, 10))
    out["cond_bracket1"] = c("cond_bracket", "top").translate((-110, 110, 787.5))
    out["cond_shoe"] = (c("brush_bar", "shoe_col").rotate((0, 0, 0), (1, 1, 1), 120).rotate((0, 0, 0), (1, 0, 0), 180)
                        .translate((-80, 159, 155+lift)))
    for i, y in enumerate((-80, 80)):
        out[f"col_rod{i}"] = m("col_rod").part.translate((-60, y, 5))
        out[f"col_bush{i}"] = m("col_bush").part.translate((-60, y, zc))
    cyc = lambda p: p.rotate((0, 0, 0), (1, 1, 1), 120)          # step 109: leaf length along x, width along y, thickness along z
    out["home_stud_lift"] = m("home_stud").part.translate((-60, 35, 25))
    out["home_leaf_lift"] = cyc(m("trip_leaf").make(10)).translate((-65, 31, 54))     # 0.5 under the carriage bottom (z 55) at lift 0
    import modules
    out.update(modules.lift_module())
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
    import collector
    for k, p in collector.stack(0).items():                # collector stack on the roll pin end, bottom 57 above the flange underside
        out["wrist_"+k] = mv(p, xa+80, 0, -255+57)
    ry = lambda p: p.rotate((0, 0, 0), (0, 1, 0), -90)
    out["boom_back"] = mv(m("boom_back").part)
    out["boom_strip"] = mv(ry(m("cond_strip").make(*m("cond_strip").variants["boom"])), 464, 87, -21)
    for k in range(4):
        out[f"boom_bar{k}"] = mv(ry(m("cond_bar").make(*m("cond_bar").variants["boom"])), 461, 87, -21+7.5+9*k)
    out["ram_shoe"] = mv(m("brush_bar").make(*m("brush_bar").variants["shoe_boom"]).rotate((0, 0, 0), (0, 0, 1), -90), xr+76, 84, -21.5)
    out["wrist_brush_bar"] = mv(m("brush_bar").part.rotate((0, 0, 0), (0, 0, 1), 180), xa+54, 0, -200)
    cyc = lambda p: p.rotate((0, 0, 0), (1, 1, 1), 120)
    out["home_stud_boom"] = mv(m("home_stud").part.rotate((0, 0, 0), (0, 1, 0), 90), 30, 0, 45)          # fixed to the boom flange, step 109
    out["home_leaf_boom"] = mv(m("trip_leaf").make(10).rotate((0, 0, 0), (0, 0, 1), -90), 59, 4, 40)   # 0.5 short of the ram foot at ext 0
    pin = m("home_pin")
    out["roll_pin"] = mv(pin.make(*pin.variants["roll"]), xa+80, 65, -260)                               # in the wrist head, 0.5 under the roll leaf
    out["roll_fibre"] = mv(cyc(m("trip_fibre").make(10)), xa+80-5, 61, -253.5)
    out["roll_leaf"] = mv(cyc(m("trip_leaf").make(10)), xa+80-5, 61, -254)
    import modules
    out.update(modules.boom_drive(zc))
    out.update(modules.roll_drive(xa, zc))
    return out

def tool(lift=0, ext=0, roll=0, variant="bar", jaws=0, edge=100):
    """tool changer and cradle gripper under the wrist head; roll = wrist roll in degrees about the wrist axis."""
    import coupling, gripper
    zc = 55+lift+100
    w, z0 = coupling.wrist_half()
    t = coupling.tool_half()
    if variant == "driver":
        import driver
        g = driver.driver()
    elif variant == "key":
        import keyturn
        g = keyturn.keyturner()
    elif variant == "brush":
        import brush_tool
        g = brush_tool.brush()
    else:
        g = gripper.gripper(0, jaws, variant, edge)
    body = m("grip_body").part
    out = dict(w); out.update(t); out.update(g)
    zt = -285-(z0+60)                                   # gripper frame z=0 relative to the boom axis
    xa = 60+ext+490
    return {k: p.rotate((0, 0, 0), (0, 0, 1), roll).translate((xa+80-20, 0, zc+zt)) if False else
            p.rotate((0, 0, 0), (0, 0, 1), roll).translate((0, 0, 0)).translate((xa+80-20, 0, zc+zt)) for k, p in out.items()}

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
              f"; carriage top {55+lift+200}, top plate underside 785, gap {785-(55+lift+200)}")
    print("column mass, steel, kg:", round(mass(column(0)), 1))
    c = column(0)
    print("rod to base socket depth, rod top into top plate: 20, 15 (rod 795 between z 5 and 800)")
    # rod bending under the boom moment: two rods, carriage bushes 200 apart, rods fixed in sockets
    print()
    for lift, ext, roll in ((0, 0, 0), (0, 0, 90), (500, 0, 0), (500, 0, 90), (0, EXT, 0), (0, EXT, 90), (500, EXT, 90), (240, 160, 45)):
        full = dict(column(lift)); full.update(boom(lift, ext)); full.update(tool(lift, ext, roll))
        ov = [o for o in lathe.overlaps(full) if o[2] > 1 and o[:2] != ("stud", "grip_body") and not (o[0].startswith(("cpl_slide", "cpl_screw")) and o[1].startswith(("cpl_slide", "cpl_screw")))]
        print(f"with tool, lift {lift} ext {ext} roll {roll}: overlaps {ov}")
    full = dict(column(0)); full.update(boom(0, EXT)); full.update(tool(0, EXT))
    print("tool mass: %.1f kg" % (sum(p.val().Volume() for k, p in tool(0, EXT).items())*7.85e-6))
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
