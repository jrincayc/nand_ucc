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
print(f"\nAssembly script (headstock and chuck): {raw_bits(strip(root / 'cadquery/assembly.py'))} bits")
