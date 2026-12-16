#!/usr/bin/env python3
"""Information in the wire schedule against the routed 3D wires (README step 86). Needs wires.txt and wire_routes.txt (written by cadquery/wire_astar.py + wire_report.py)."""
import lzma, math, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
FILT = [{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME}]
bits = lambda b: 8*len(lzma.compress(b, format=lzma.FORMAT_RAW, filters=FILT))
sched = [l for l in (root/"wires.txt").read_text().splitlines() if l.strip()]
routes = [l for l in (root/"wire_routes.txt").read_text().splitlines() if l.strip()]
ids = {r.split()[0] for r in routes}
rows = [l for l in sched if l.split()[0] in ids]
enc = lambda ls: ("\n".join(ls)+"\n").encode()
bs_all, bs_s, br = bits(enc(sched)), bits(enc(rows)), bits(enc(routes))
nums = lambda ls: sum(len([t for t in l.replace(",", " ").split()[1:] if t.replace(".", "").replace("-", "").isdigit()]) for l in ls)
print(f"schedule, all {len(sched)} wires: {bs_all} bits ({bs_all/len(sched):.0f} per wire)")
print(f"schedule, the {len(rows)} sampled wires: {bs_s} bits ({bs_s/len(rows):.0f} per wire)")
print(f"routes, the {len(routes)} sampled wires (corner points and terminals): {br} bits ({br/len(routes):.0f} per wire)")
print(f"numbers per wire: schedule {nums(rows)/len(rows):.1f}, routes {nums(routes)/len(routes):.1f}")
print(f"multiplier, routes alone over the schedule rows (same wires): {br/bs_s:.1f}")
print(f"multiplier, schedule plus routes over the schedule (same wires): {(bits(enc(rows+routes)))/bs_s:.1f}")
print(f"multiplier against the all-wire schedule's per-wire figure: {br/len(routes)/(bs_all/len(sched)):.1f}")
