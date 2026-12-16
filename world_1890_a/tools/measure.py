#!/usr/bin/env python3
"""Bits per file as raw LZMA2; comments and blank lines stripped."""
import lzma, re, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
FILT = [{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME}]

def strip(path):
    mark = "//" if path.suffix == ".scad" else "#"
    out = (re.sub(re.escape(mark) + ".*", "", l).rstrip()
           for l in path.read_text().splitlines())
    return ("\n".join(l for l in out if l.strip()) + "\n").encode()

def raw_bits(data):
    return 8 * len(lzma.compress(data, format=lzma.FORMAT_RAW, filters=FILT))

three = ["spindle", "cross_slide", "lead_screw"]
names = three
tools = [("OpenSCAD", "parts", "scad", "lib/features.scad"),
         ("CadQuery", "cadquery/parts", "py", "cadquery/lib/features.py")]

def table(rows):
    print("| Kind | Part | Raw bytes | LZMA2 bits |\n|---|---|---|---|")
    for kind, d, ext in rows:
        blobs = [strip(root / d / f"{n}.{ext}") for n in names]
        for n, b in zip(names, blobs):
            print(f"| {kind} | {n} | {len(b)} | {raw_bits(b)} |")
        print(f"| {kind} | **mean, each file alone** | {sum(map(len,blobs))//3} | {sum(map(raw_bits,blobs))//3} |")
        print(f"| {kind} | **mean, combined** | | {raw_bits(b''.join(blobs))//3} |")

table([(f"geometry, {t}", d, e) for t, d, e, _ in tools]
      + [("specification", "spec", "txt"), ("process plan", "plans", "txt")])
print()
for t, _, _, lib in tools:
    b = strip(root / lib)
    allb = b + b"".join(strip(root / d / f"{n}.{e}") for tt, d, e, _ in tools if tt == t for n in names)
    print(f"{t}: shared library {len(b)} bytes, {raw_bits(b)} bits; library plus 3 parts together {raw_bits(allb)} bits")

# All CadQuery parts
allp = sorted(p.stem for p in (root / "cadquery/parts").glob("*.py") if all((root / d / (p.stem+".txt")).exists() for d in ("plans_x", "spec", "plans")))
print(f"\n## All {len(allp)} CadQuery part types with plans\n")
print("| Kind | mean, each alone | mean, combined |\n|---|---|---|")
for kind, d, e in [("geometry", "cadquery/parts", "py"), ("specification", "spec", "txt"),
                   ("process plan", "plans", "txt")]:
    blobs = [strip(root / d / f"{n}.{e}") for n in allp]
    a, c = sum(map(raw_bits, blobs))//len(allp), raw_bits(b"".join(blobs))//len(allp)
    print(f"| {kind} | {a} | {c} |")
scripts = b"".join(strip(root / "cadquery" / f) for f in ("assembly.py", "lathe.py", "gearbox.py", "spindle_drive.py", "stations.py"))
print(f"\nAssembly scripts (including their checks): {raw_bits(scripts)} bits")
libs = b"".join(strip(p) for p in sorted((root / "cadquery/lib").glob("*.py")))
print(f"CadQuery shared libraries: {raw_bits(libs)} bits")

# Expanded plans: size alone, combined, and added bits given the geometry script
print("\n## Expanded plans (all parts)\n")
first = ("spindle", "coupling", "saddle")      # written first, with LOCATE lines nearly throughout
G = {n: strip(root / f"cadquery/parts/{n}.py") for n in allp}
T = {n: strip(root / f"plans/{n}.txt") for n in allp}
X = {n: strip(root / f"plans_x/{n}.txt") for n in allp}
def stats(ns, P):
    alone = sum(raw_bits(P[n]) for n in ns)//len(ns)
    comb = raw_bits(b"".join(P[n] for n in ns))//len(ns)
    given = sum(raw_bits(G[n]+P[n])-raw_bits(G[n]) for n in ns)//len(ns)
    return alone, comb, given
print("| Set | Plan | mean alone | mean combined | mean given own geometry |\n|---|---|---|---|---|")
for label, ns in [(f"all {len(allp)}", allp), ("first 3", list(first)),
                  (f"other {len(allp)-3}", [n for n in allp if n not in first])]:
    for kind, P in (("terse", T), ("expanded", X)):
        print(f"| {label} | {kind} | " + " | ".join(map(str, stats(ns, P))) + " |")
allg = b"".join(G.values()); allx = b"".join(X.values())
print(f"\nAll expanded plans, given all geometry scripts: {(raw_bits(allg+allx)-raw_bits(allg))//len(allp)} bits per part")
def without(data, words):
    return b"\n".join(l for l in data.split(b"\n") if not l.startswith(words))
bare = {n: without(X[n], (b"LOCATE", b"CHECK")) for n in allp}
for label, ns in (("first 3", first), (f"all {len(allp)}", allp)):
    a, b = raw_bits(b"".join(X[n] for n in ns)), raw_bits(b"".join(bare[n] for n in ns))
    print(f"LOCATE and CHECK lines, {label}, combined: {(a-b)//len(ns)} bits per part")
rules = "\n".join((root / "plans_x/RULES.md").read_text().splitlines()[1:]).encode()
print(f"Shared rules (draft): {raw_bits(rules)} bits")
