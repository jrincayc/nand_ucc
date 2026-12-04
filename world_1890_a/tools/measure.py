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
allp = sorted(p.stem for p in (root / "cadquery/parts").glob("*.py"))
print(f"\n## All {len(allp)} CadQuery part types\n")
print("| Kind | mean, each alone | mean, combined |\n|---|---|---|")
for kind, d, e in [("geometry", "cadquery/parts", "py"), ("specification", "spec", "txt"),
                   ("process plan", "plans", "txt")]:
    blobs = [strip(root / d / f"{n}.{e}") for n in allp]
    a, c = sum(map(raw_bits, blobs))//len(allp), raw_bits(b"".join(blobs))//len(allp)
    print(f"| {kind} | {a} | {c} |")
scripts = b"".join(strip(root / "cadquery" / f) for f in ("assembly.py", "lathe.py"))
print(f"\nAssembly scripts (including their checks): {raw_bits(scripts)} bits")
libs = b"".join(strip(p) for p in sorted((root / "cadquery/lib").glob("*.py")))
print(f"CadQuery shared libraries: {raw_bits(libs)} bits")

# Expanded plans: size alone, and added bits given the geometry script
print("\n## Expanded-plan test\n")
print("| Part | terse plan | expanded plan | terse, given geometry | expanded, given geometry |\n|---|---|---|---|---|")
tot = [0]*4
for n in ("spindle", "coupling", "saddle"):
    g = strip(root / f"cadquery/parts/{n}.py")
    t, x = strip(root / f"plans/{n}.txt"), strip(root / f"plans_x/{n}.txt")
    row = [raw_bits(t), raw_bits(x), raw_bits(g+t)-raw_bits(g), raw_bits(g+x)-raw_bits(g)]
    tot = [a+b for a, b in zip(tot, row)]
    print(f"| {n} | " + " | ".join(map(str, row)) + " |")
print("| **mean** | " + " | ".join(str(v//3) for v in tot) + " |")
xs = [strip(root / f"plans_x/{n}.txt") for n in ("spindle", "coupling", "saddle")]
ts = [strip(root / f"plans/{n}.txt") for n in ("spindle", "coupling", "saddle")]
print(f"\nThree plans compressed together, per plan: terse {raw_bits(b''.join(ts))//3}, expanded {raw_bits(b''.join(xs))//3}")
rules = "\n".join((root / "plans_x/RULES.md").read_text().splitlines()[1:]).encode()
print(f"Shared rules (draft): {raw_bits(rules)} bits")
