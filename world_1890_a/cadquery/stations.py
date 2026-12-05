# Receiving and output stations with cradles, and the arm dock, placed beside the lathe.
import importlib, math
import cadquery as cq
import lathe
m = lambda n: importlib.import_module("parts."+n)
BENCH = -240
PLACE = {"in": (350, -200), "out": (350, -590)}     # x, z of each station
DOCK = (720, -390)                                  # provisional: the arm is not designed

def station(v="long"):
    """station and cradle in the plate frame: x across, y along, z up from the station face."""
    plate, cradle = m("station_plate"), m("cradle_plate")
    za = plate.variants[v][1]
    seat = cradle.variants[v]
    out = {"plate": plate.make(*plate.variants[v]),
           "cone0": m("seat_cone").part.translate((-60, -za, 0)),
           "cone1": m("seat_cone").part.translate((-60, za, 0)),
           "pad": m("seat_pad").part.translate((60, 0, 0))}
    up = m("seat_pad").make.__defaults__[1]
    out["cradle"] = cradle.make(*seat).translate((0, 0, up))
    for i, y in enumerate((-seat[2], seat[2])):
        out[f"vee{i}"] = (m("v_block").part.rotate((0, 0, 0), (1, 0, 0), 90)
                          .translate((0, y+10, up+cradle.t)))
    return out

def dock():
    d = m("dock_plate")
    cone, pad = m("seat_cone"), m("seat_pad")
    out = {"plate": d.part, "stud": m("pull_stud").part}
    for i, p in enumerate(d.seats[:2]):
        out[f"cone{i}"] = cone.make(*cone.variants["dock"]).translate((*p, 0))
    out["pad"] = pad.make(*pad.variants["dock"]).translate((*d.seats[2], 0))
    return out

def to_lathe(p, x, y, z):
    return p.rotate((0, 0, 0), (1, 0, 0), -90).translate((x, y, z))

def items(v="long"):
    out = {}
    for n, (x, z) in PLACE.items():
        for k, p in station(v).items():
            out[f"{n}_{k}"] = to_lathe(p, x, BENCH+12, z)
    for k, p in dock().items():
        out["dock_"+k] = to_lathe(p, DOCK[0], BENCH+15, DOCK[1])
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
    k = dock()                        # stand-in for the arm half: a plate with d24 holes
    arm = cq.Workplane().box(360, 280, 12, centered=(True, True, False)).translate((0, 0, 30.196))
    for x, y in m("dock_plate").seats[:2]+[(0, 0)]:
        arm = arm.cut(cq.Workplane().add(cq.Solid.makeCylinder(12 if x else 22, 80, cq.Vector(x, y, 0))))
    print("dock gaps to arm plate (cone0, cone1, pad):",
          [round(arm.val().distance(k[n].val()), 3) for n in ("cone0", "cone1", "pad")])
    full = lathe.items()
    import gearbox, spindle_drive
    full.update(gearbox.items()); full.update(spindle_drive.items())
    st = items()
    full.update(st)
    print("overlaps with lathe and drives:", list(lathe.overlaps(full, set(st))))
