"""Total description size of the lathe/arm/car design: LZMA2 raw bits of each kind of file, alone-concatenated.
Run from world_1890_a/:  python3 tools/corpus_bits.py"""
import glob, lzma, os
F = [{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME}]
def bits(files):
    b = b"".join(open(f, "rb").read() for f in sorted(files))
    return len(b), 8*len(lzma.compress(b, format=lzma.FORMAT_RAW, filters=F))
TOOLING = {"swing", "check", "view", "wire_astar", "wire_report", "wire_route"}
sets = {
 "part geometry (cadquery/parts)": glob.glob("cadquery/parts/*.py"),
 "specifications (spec)": glob.glob("spec/*.txt"),
 "process plans, human (plans)": glob.glob("plans/*.txt"),
 "process plans, checkable (plans_x)": glob.glob("plans_x/*.txt"),
 "assembly scripts (cadquery/*.py, placement of parts)": [f for f in glob.glob("cadquery/*.py") if os.path.basename(f)[:-3] not in TOOLING],
 "checking and viewing tools (swing, check, view, wire router)": [f for f in glob.glob("cadquery/*.py") if os.path.basename(f)[:-3] in TOOLING],
 "shared libraries (cadquery/lib)": glob.glob("cadquery/lib/*.py"),
 "wire schedule (wires.txt)": ["wires.txt"],
}
tot = 0
print("| Kind | files | raw bytes | LZMA2 bits |\n|---|---|---|---|")
for k, v in sets.items():
    n, b = bits(v); print(f"| {k} | {len(v)} | {n} | {b} |")
    if k != "process plans, human (plans)": tot += b
print(f"| sum, without the human-readable plans (the checkable plans replace them) | | | {tot} |")
allf = [f for k, v in sets.items() if k != "process plans, human (plans)" for f in v]
n, b = bits(allf); print(f"| everything in one stream | {len(allf)} | {n} | {b} |")
