# Rim gripper (120 degree V pads, grip_jaw.make_rim) carrying a d230 x 60 disc to the chuck: usage  CC=60 python chuck_load_rim.py -72 -80
# Argument: disc centre z. Spigot d80 x 26 in the jaws (z -68..-42): disc centre -98 (disc z -128..-68). Saddle parked at -480, cross slide c from CC.
import sys, os
sys.path.insert(0, '.')
import cadquery as cq
CC = float(os.environ.get("CC", "0"))
import swing, lathe, stations
PC = 130                                             # pad centre under the body bottom (grip_jaw.make_rim)
for Zc in [float(a) for a in sys.argv[1:]]:
    it = lathe.items(-480, CC, station=0); base = {**it, **stations.items(arm=False)}
    p = swing.pose(0, Zc, PC, "rim", 180, f"rim gripper, disc centre z {Zc}", 1)
    if not p: continue
    import importlib
    db = importlib.import_module('parts.disc_blank').part
    disc = db.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Zc+30+26))      # spigot toward +z: z Zc+56 .. Zc+30
    sp = disc.intersect(cq.Workplane().add(cq.Solid.makeCylinder(41, 26, cq.Vector(0, 0, Zc+30), cq.Vector(0, 0, 1))))
    swing.clash(p, base, f"z {Zc} arm vs lathe")
    ov = [(k, round(v.val().intersect(disc.val()).Volume())) for k, v in base.items() if not k.startswith("jaw") and v.val().intersect(disc.val()).Volume() > 0.5]
    print("  disc (not jaws) vs lathe:", ov, "; spigot vs jaws:", [(k, round(v.val().intersect(sp.val()).Volume())) for k, v in base.items() if k.startswith('jaw') and v.val().intersect(sp.val()).Volume() > 0.5]); sys.stdout.flush()
