#!/usr/bin/env python3
"""Show the lathe as designed so far.  python view.py --help"""
import argparse, sys
sys.dont_write_bytecode = True
import cadquery as cq
from cadquery.vis import show
import lathe

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--zc", type=float, default=-330, help="saddle position, -620 to -158")
p.add_argument("--c", type=float, default=0, help="cross-slide position, -60 to 70")
p.add_argument("--jaws", type=float, default=50, help="jaw pin radius, 26 to 50")
p.add_argument("--station", type=int, default=0, choices=range(4),
               help="turret: 0 turning, 1 probe, 2 parting, 3 boring")
p.add_argument("--tail", type=float, nargs="?", const=-480, metavar="Z", help="add the tailstock, centre point at Z")
p.add_argument("--steady", type=float, metavar="Z", help="add the steady rest at Z (put the saddle at Z-130 or less)")
p.add_argument("--gearbox", action="store_true", help="add the thread gearbox")
p.add_argument("--drive", action="store_true", help="add the spindle drive")
p.add_argument("--power", action="store_true", help="add the half-nut rod, the conductor bars and shoes, and the carriage selector")
p.add_argument("--stations", action="store_true", help="add the stations, cradles and dock")
p.add_argument("--dock", action="store_true", help="show only the arm dock: dock plate, arm base, latch and turntable (close-up)")
p.add_argument("--brake", action="store_true", help="show only the turntable drive and its brake release (wedge, bracket, magnet, stand), close-up; wedge in the band ears")
p.add_argument("--brake-on", action="store_true", help="with --brake: brake applied (wedge 8 mm out)")
p.add_argument("--shift", type=float, default=0, help="lead screw endways shift, -2 to 2")
p.add_argument("--open", action="store_true", help="open the half nut")
p.add_argument("--cutaway", action="store_true", help="remove the half with positive x")
p.add_argument("--true-thread", action="store_true", help="real lead screw thread (slow)")
p.add_argument("--step", metavar="FILE", help="write a STEP file instead of opening a window")
p.add_argument("--png", metavar="FILE", help="write a picture instead of opening a window")
a = p.parse_args()

parts = {} if a.brake else lathe.items(a.zc, a.c, a.open, a.jaws, a.station, a.shift)
if a.gearbox:
    import gearbox
    parts.update(gearbox.items())
if a.drive:
    import spindle_drive
    parts.update(spindle_drive.items())
if a.power:
    import halfnut, carriage_power
    parts.update(halfnut.items(a.zc, a.open))
    parts.update(carriage_power.fixed())
    parts.update(carriage_power.moving(a.zc))
if a.stations:
    import stations
    parts.update(stations.items())
if a.dock:
    import stations
    parts = {k: v for k, v in stations.items().items() if k.startswith("dock_")}
if a.brake:
    import brake_release
    parts = brake_release.world()
    parts.update(brake_release.items(not a.brake_on))
if a.tail is not None:
    parts.update(lathe.tailstock(a.tail))
    parts["head_centre"] = lathe.m("head_centre").part
if a.steady is not None:
    parts.update(lathe.steady(a.steady))
if a.true_thread:
    from parts.lead_screw import part
    parts["lead_screw"] = part.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, -140-lathe.H, -43+a.shift))
if a.cutaway:
    cut = cq.Workplane().box(400, 500, 1200, centered=False).translate((0, -300, -800))
    parts = {k: v.cut(cut) for k, v in parts.items()}

colors = ["goldenrod", "steelblue", "tomato", "seagreen", "gray", "orchid"]
assy = cq.Assembly()
for i, (name, part) in enumerate(parts.items()):
    if part.solids().vals():
        assy.add(part, name=name, color=cq.Color(colors[i % len(colors)]))

if a.step:
    assy.export(a.step)
else:
    view = dict(roll=0, elevation=25, azimuth=90 if a.cutaway else 55, zoom=1.2)
    if a.png:
        view.update(screenshot=a.png, interact=False, width=1400, height=800)
    show(assy, **view)
