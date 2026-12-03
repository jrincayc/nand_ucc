#!/usr/bin/env python3
"""Bits per file: raw, xz -9, raw LZMA2; comments and blank lines stripped."""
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

names = ["spindle", "cross_slide", "lead_screw"]
print("| Kind | Part | Raw bytes | xz bits | LZMA2 bits |\n|---|---|---|---|---|")
for kind, d, ext in [("geometry", "parts", "scad"), ("specification", "spec", "txt"),
                     ("process plan", "plans", "txt")]:
    blobs = []
    for n in names:
        b = strip(root / d / f"{n}.{ext}")
        blobs.append(b)
        print(f"| {kind} | {n} | {len(b)} | {8*len(lzma.compress(b, preset=9))} | {raw_bits(b)} |")
    print(f"| {kind} | **mean, each file alone** | {sum(map(len,blobs))//3} | | {sum(map(raw_bits,blobs))//3} |")
    print(f"| {kind} | **mean, combined** | | | {raw_bits(b''.join(blobs))//3} |")
lib = strip(root / "lib/features.scad")
print(f"\nShared library (once): {len(lib)} bytes, {raw_bits(lib)} bits")
