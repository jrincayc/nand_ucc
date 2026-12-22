# Receiving and output stations with cradles, and the arm dock, placed beside the lathe.
import importlib, math
import cadquery as cq
import lathe
m = lambda n: importlib.import_module("parts."+n)
BENCH = -240
DOCKY = BENCH+150                                   # height of the dock plate top: the dock plate is on the rail car (section 21), 150 above the bench
PLACE = {"in": (780, 217), "out": (720, -1000)}      # x, z: 610 from the dock (the arm's nearest reach); the input station is 60 off the dock line so the bar clears the spindle motor (README 123)
DOCK = (720, -390)                                  # provisional: the arm is not designed

DRUM = 90                                           # height of the collector drum under the column

def station(v="long"):
    """station and cradle in the plate frame: x across, y along, z up from the station face."""
    plate, cradle = m("station_plate"), m("cradle_plate")
    za = plate.variants[v][1]
    seat = cradle.variants[v]
    out = {"plate": plate.make(*plate.variants[v]),
           "cone0": m("seat_cone").part.translate((-60, -za, 0)),
           "cone1": m("seat_cone").part.translate((-60, za, 0)),
           "pad": m("seat_pad").part.translate((60, 0, 0)),
           "sleeve0": m("st_sleeve").part.translate((-60, -za, 0)),
           "sleeve1": m("st_sleeve").part.translate((-60, za, 0))}
    strip = m("stn_strip")                                 # step 110: terminal strip on the bench beside the -x edge, two d1.0 wires from the cone spigots
    out["strip"] = strip.make(*strip.variants["short"]) if v == "short" else strip.part
    import wire_route
    for i, y in enumerate((-za, za)):
        out[f"wire{i}"] = wire_route.tube([(-65.5, y, -9), (-108, y, -9), (-108, y, -3), (-120, y, -3), (-120, y, -6)])
    up = m("seat_pad").make.__defaults__[1]
    out["cradle"] = cradle.make(*seat).translate((0, 0, up))
    for i, y in enumerate((-seat[2], seat[2])):
        out[f"vee{i}"] = (m("v_block").part.rotate((0, 0, 0), (1, 0, 0), 90)
                          .translate((0, y+10, up+cradle.t)))
    return out

def dock():
    d = m("dock_plate")
    cone, pad = m("seat_cone"), m("seat_pad")
    stud = m("pull_stud")
    out = {"plate": d.part, "stud": stud.make(*stud.variants["dock"])}
    for i, (x, y) in enumerate(((44, -14), (44, 14), (60, -14), (60, 14))):
        out[f"post{i}"] = m("cpl_post").make(*m("cpl_post").variants["dock"]).translate((x, y, -36))
        out[f"post_ins{i}"] = m("ins_bush").make(*m("ins_bush").variants["dockpost"]).translate((x, y, -30))
    for i, p in enumerate(d.seats[:2]):
        out[f"cone{i}"] = cone.make(*cone.variants["dock"]).translate((*p, 0))
    out["pad"] = pad.make(*pad.variants["dock"]).translate((*d.seats[2], 0))
    return out

def arm_dock(shift=0, lift=0, ext=0):
    """arm half of the dock in the dock frame: shift 0 = latched, -25 = latch open."""
    z0 = m("seat_pad").make(*m("seat_pad").variants["dock"]).val().BoundingBox().zmax
    out = {"arm_base": m("arm_base").part.translate((0, 0, z0)),
            "arm_slide": m("latch_slide").part.translate((0, shift, z0+22)),
            "arm_screw": m("latch_screw").part.translate((0, 0, z0+31)),
            "arm_deck": m("turn_deck").part.translate((0, 0, z0+40)),
            "arm_ring": m("turn_ring").part.translate((0, 0, z0+58.5)),
            "arm_table": m("turn_table").part.translate((0, 0, z0+61.5)),
            "arm_rim": m("turn_rim").part.translate((0, 0, z0+61.5)),
            "arm_pin": m("turn_pin").part.translate((0, 0, z0+60))}
    for i, (x, y) in enumerate(((92.388, 38.268), (-38.268, 92.388), (-92.388, -38.268), (38.268, -92.388))):   # rim dowels (step 101)
        out[f"rim_dowel{i}"] = m("rim_dowel").part.translate((x, y, z0+61.5))
    # turntable home contact (step 107), built at angle 0 on +x then turned to angle 180 (-x)
    cyc = lambda p: p.rotate((0, 0, 0), (1, 1, 1), 120)          # part (x, y, z) -> (z, x, y): length along x, width along y, thickness along z
    home = {"home_pin": m("home_pin").part.translate((105, 0, z0+61.5+24)),
            "home_post": m("home_post").part,
            "home_fibre": cyc(m("trip_fibre").make(10)).translate((101, -4, 130.5)),
            "home_leaf": cyc(m("trip_leaf").make(10)).translate((101, -4, 130))}
    for k, p in home.items():
        out[k] = p.rotate((0, 0, 0), (0, 0, 1), 180)
    for i, (x, y) in enumerate(((44, -14), (44, 14), (60, -14), (60, 14))):
        out[f"pin{i}"] = m("cpl_pin").part.translate((x, y, z0-4))
        out[f"pin_ins{i}"] = m("ins_bush").part.translate((x, y, z0))
    import arm
    col = arm.column(lift)
    col.update(arm.boom(lift, ext))
    for k, p in col.items():
        out[k] = p.translate((0, 0, z0+91.5+DRUM))             # column frame sits on the drum, DRUM above the table top
    import collector
    out["arm_drum"] = m("col_drum").part.translate((0, 0, z0+91.5))
    for k, p in collector.stack(0).items():
        out["turn_"+k] = p.translate((0, 0, z0+91.5+41))
    bar = m("brush_bar")
    out["turn_brush_bar"] = bar.make(*bar.variants["turn"]).translate((26, 0, z0+91.5+40))
    import turndrive, modules
    for k, p in turndrive.drive().items():
        out[k] = p.translate((0, 0, z0))
    for k, p in modules.hub_module().items():
        out[k] = p.translate((0, 0, z0))
    return out

def to_lathe(p, x, y, z):
    return p.rotate((0, 0, 0), (1, 0, 0), -90).translate((x, y, z))

def items(v="long", arm=True):
    out = {}
    for n, (x, z) in PLACE.items():
        for k, p in station(v).items():
            out[f"{n}_{k}"] = to_lathe(p, x, BENCH+12, z)
    for k, p in dock().items():
        out["dock_"+k] = to_lathe(p, DOCK[0], DOCKY, DOCK[1])
    import car
    for k, p in car.car().items():
        out[k] = to_lathe(p, DOCK[0], DOCKY, DOCK[1])
    if arm:
        for k, p in arm_dock().items():
            out["dock_"+k] = to_lathe(p, DOCK[0], DOCKY, DOCK[1])
    return out

if __name__ == "__main__":
    for v in ("long", "short"):
        s = station(v)
        print(v, "invalid/multi-solid:", [k for k, p in s.items() if not p.val().isValid() or len(p.solids().vals()) != 1])
        print(v, "overlaps seated:", list(lathe.overlaps(s)))
        print(v, "gaps cradle to cone0, cone1, pad:",
              [round(s["cradle"].val().distance(s[k].val()), 3) for k in ("cone0", "cone1", "pad")])
        up = m("seat_pad").make.__defaults__[1] + m("cradle_plate").t
        vee = m("v_block")
        zv = m("cradle_plate").variants[v][2]
        for d, l in ((8, 2*zv+40), (95, 370 if v == "long" else 60), (230, 45)):
            if d == 230 and v == "long":
                continue
            axis = up+vee.base+d/2*math.sqrt(2)
            work = cq.Workplane().add(cq.Solid.makeCylinder(d/2, l, cq.Vector(0, -l/2, axis+0.01), cq.Vector(0, 1, 0)))
            hit = [k for k, p in s.items() if p.val().intersect(work.val()).Volume() > 0.5]
            rest = [round(s[f"vee{i}"].val().distance(work.val()), 3) for i in (0, 1)]
            mass = math.pi*d*d/4*l*7.85e-6
            print(f"  work d{d} x {l}: hits {hit}, gap to vees {rest}, {mass:.1f} kg")
    cradle = m("cradle_plate")
    for v in ("long", "short"):
        kg = (cradle.make(*cradle.variants[v]).val().Volume()+2*m("v_block").part.val().Volume())*7.85e-6
        print(f"{v} cradle {kg:.1f} kg")
    c = m("seat_cone").make.__defaults__
    print("capture, mm each way:", (cradle.hole-c[1])/2)
    k, a = dock(), arm_dock()
    print("dock gaps to arm base (cone0, cone1, pad):", [round(a["arm_base"].val().distance(k[n].val()), 3) for n in ("cone0", "cone1", "pad")])
    for sh in (0, -25, -12):
        a = arm_dock(sh)
        both = dict(k); both.update(a)
        print("arm on dock, latch shift", sh, "overlaps:", list(lathe.overlaps(both)))
        print("  stud head to slide:", round(k["stud"].val().distance(a["arm_slide"].val()), 3),
              "; slide to base floor:", round(a["arm_slide"].val().distance(a["arm_base"].val()), 3))
    a = arm_dock(0)
    d = lambda p, q: round(a[p].val().distance(a[q].val()), 3)
    print("turntable gaps: deck to hub", d("arm_deck", "arm_base"), "; ring to table", d("arm_ring", "arm_table"),
          "; table to deck", d("arm_table", "arm_deck"), "; slide to deck", d("arm_slide", "arm_deck"),
          "; pin to table", d("arm_pin", "arm_table"))
    full = lathe.items()
    import gearbox, spindle_drive
    full.update(gearbox.items()); full.update(spindle_drive.items())
    st = items()
    full.update(st)
    print("overlaps with lathe and drives (arm half docked):", [o for o in lathe.overlaps(full, set(st)) if o[:2] != ("dock_arm_slide", "dock_arm_screw")])
    bb = lambda k: [round(v) for v in (st[k].val().BoundingBox().xmin, st[k].val().BoundingBox().xmax, st[k].val().BoundingBox().zmin, st[k].val().BoundingBox().zmax)]
    print("dock plate x, z extent in the lathe frame:", bb("dock_plate"), "; station plates:", bb("in_plate"), bb("out_plate"))
