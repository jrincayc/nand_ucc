"""Memory-side build data: ROM rope plates (R5), RAM plates (word-organised, anticoincidence select), line-driver and clock boards, rack layout.
Standard library only.  Writes out/: rom_cores.csv, rom_discs.csv, rope_threading.csv, ram_cores.csv, ram_wires.csv, drivers.csv, clock_boards.csv, assembly.csv, summary.md
Same CSV schema as cad/cpu/out/*_cores.csv so cad/plate_out.py handles every part.
Usage: python3 gen_mem.py [rom_image.prog.txt]   (default netlist_sim/data/SHOP9.prog.txt; its `rom` line is a SAMPLE image: the shop mock, not final firmware)"""
import sys, os, csv, math
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
ROOT = os.path.join(HERE, "..", "..")
img = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "netlist_sim", "data", "SHOP9.prog.txt")
PITCH, N, STACK_PITCH, ROM_PITCH = 14.0, 16, 14.0, 22.0       # ROM_PITCH: plate, 1 cm2 disc board 8 mm above it (CHOICE)
SEL_N, SET_N, S0_N = 2, 1, 4                                  # ROM.md: select reset winding, row set winding, S0 turns per sense wire
RS_N, RC_N, RB_N, RO_N = 10, 10, 5, 8                         # RAM select core: row, column, bias, output turns (RAM_LSM.md)

# ------------------------------------------------------------ ROM image and the word map of netlist_sim (main.rs rom_word)
rom = bytearray(8192)
for l in open(img):
    if l.startswith("rom "):
        b = bytes.fromhex(l.split()[1]); rom[:len(b)] = b
def rom_word(r, c):
    cl, ch = c & 7, c >> 3
    a = (r << 1) | (cl << 7) | ((ch & 1) << 10) | (((ch >> 1) & 1) << 11) | (((ch >> 2) & 1) << 13)
    a = a if a & 0x2000 else a | 0x1000
    return (a - 0x1000) >> 1
words = {}
for r in range(64):
    for c in range(64): words[(r, c)] = rom_word(r, c)
assert sorted(words.values()) == list(range(4096)), "word map is not a bijection onto 4,096 words"
def wval(wi): return rom[2 * wi] | rom[2 * wi + 1] << 8
def xyz(plate, row, col, pitch):
    return ((col - (N - 1) / 2) * PITCH, (row - (N - 1) / 2) * PITCH, plate * pitch)
hdr = ["id", "name", "kind", "level", "phase", "plate", "row", "col", "x_mm", "y_mm", "z_mm", "turns_total", "windings"]
rows_rom, discs, thread = [], [], []
slot_of = {}
ones_wire = Counter()
for (r, c), wi in sorted(words.items(), key=lambda x: x[1]):
    g = c // 4; row = r // 4; col = (r % 4) * 4 + (c % 4)
    v = wval(wi); k1 = bin(v).count("1")
    x, y, z = xyz(g, row, col, ROM_PITCH)
    rows_rom.append([wi, f"W{wi}", "ROPE", 0, "", g, row, col, f"{x:.1f}", f"{y:.1f}", f"{z:.1f}", SEL_N + SET_N + k1, 3 + k1])
    discs.append([wi, f"D{wi}", g, row, col, f"row line {r}", f"col line {c}", "0.5 to 1 cm2 Cu2O"])
    slot_of[wi] = (g, row, col)
    for k in range(16):
        if v >> k & 1: ones_wire[(g, k)] += 1
# S0 plate (plate 16): one small core per sense wire (group, bit), 4 turns
for g in range(16):
    for k in range(16):
        x, y, z = xyz(16, g, k, ROM_PITCH)
        rows_rom.append([4096 + g * 16 + k, f"S0_{g}_{k}", "S0", 0, "", 16, g, k, f"{x:.1f}", f"{y:.1f}", f"{z:.1f}", S0_N, 1])
with open(f"{out}/rom_cores.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(hdr); w.writerows(rows_rom)
with open(f"{out}/rom_discs.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["disc", "name", "plate", "row", "col", "row_line", "col_line", "area"]); w.writerows(discs)
# rope threading: wire (g, k) runs a serpentine over the 256 slots of plate g and is threaded THROUGH the cores whose bit k is 1
by_group = {g: {} for g in range(16)}
for wi, (g, row, col) in slot_of.items(): by_group[g][(row, col)] = wi
def serp(g):
    for row in range(N):
        for col in (range(N) if row % 2 == 0 else range(N - 1, -1, -1)): yield (row, col)
total_pass, max_ones = 0, 0
with open(f"{out}/rope_threading.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["group", "bit", "wire", "cores_threaded", "length_mm", "threaded_slots_in_path_order(row.col)"])
    for g in range(16):
        for k in range(16):
            path = [rc for rc in serp(g) if wval(by_group[g][rc]) >> k & 1]
            ones = len(path); total_pass += ones; max_ones = max(max_ones, ones)
            ln = N * N * PITCH + 150                      # serpentine over the plate plus 150 mm of lead to the S0 core
            w.writerow([g, k, f"G{g}B{k}", ones, f"{ln:.0f}", " ".join(f"{r}.{c}" for r, c in path)])
rope_wire_m = 256 * (N * N * PITCH + 150) / 1000
# ROM row set lines (64, one turn through the 64 cores of a row r) and select: row line r, column line c

# ------------------------------------------------------------ RAM: plate 0 select cores, plates 1..8 bit planes, plate 9 sense chains (8 x 5)
rows_ram, ram_wires = [], []
for x_ in range(16):
    for y_ in range(16):
        wd = x_ * 16 + y_
        px, py, pz = xyz(0, x_, y_, STACK_PITCH)
        rows_ram.append([wd, f"S{wd}", "SEL", 0, "", 0, x_, y_, f"{px:.1f}", f"{py:.1f}", f"{pz:.1f}", RS_N + RC_N + RB_N + RO_N, 4])
        for b in range(8):
            px, py, pz = xyz(1 + b, x_, y_, STACK_PITCH)
            rows_ram.append([256 + b * 256 + wd, f"M{wd}.{b}", "MEM", 0, "", 1 + b, x_, y_, f"{px:.1f}", f"{py:.1f}", f"{pz:.1f}", 4, 4])
cid = 2304
for b in range(8):
    for s in range(5):
        px, py, pz = xyz(9, b, s, STACK_PITCH)
        rows_ram.append([cid, f"SC{b}.{s}", "SENSE", 0, "", 9, b, s, f"{px:.1f}", f"{py:.1f}", f"{pz:.1f}", 8, 2]); cid += 1
with open(f"{out}/ram_cores.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(hdr); w.writerows(rows_ram)
stack_h_ram = 8 * STACK_PITCH
ram_wires += [("word loop", 256, "S output winding 8 turns, then 1 turn through each of the 8 cores at the same (x, y) on plates 1 to 8; swamp 3.5 ohm", 8 * STACK_PITCH + 120),
              ("row winding", 16, "10 turns on each of the 16 select cores of row x, in series; row driver 0.73 A", 10 * 16 * 8 + 16 * PITCH + 200),
              ("column winding", 16, "10 turns on each of the 16 select cores of column y, in series, opposite sense; column driver 0.73 A", 10 * 16 * 8 + 16 * PITCH + 200),
              ("bias winding", 1, "5 turns on all 256 select cores in series, 0.5 A", 5 * 256 * 8 + 256 * PITCH * 0.5 + 400),
              ("sense line", 8, "1 turn through each of the 256 cores of plane b, at least 2 ohm in the loop, to a 5-core sense chain", 256 * PITCH + 300),
              ("information line", 16, "2 per plane (aiding and opposing, bipolar), through all 256 cores of the plane", 256 * PITCH + 300)]
with open(f"{out}/ram_wires.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["wire", "count", "route", "length_each_mm"]); w.writerows(ram_wires)
ram_wire_m = sum(n * l for _, n, _, l in ram_wires) / 1000

# ------------------------------------------------------------ driver and clock boards
drv = [("RAM row", 16, "0.73 A current source, 10 V + 13 ohm, PMA power core switch", "RAM_LSM.md"),
       ("RAM column", 16, "0.73 A current source, opposing, 'read AND NOT column' decode", "RAM_LSM.md"),
       ("RAM information", 16, "bipolar 0.09 A per line (2 per plane)", "RAM_LSM.md"),
       ("ROM row select", 64, "push-pull voltage line, 1.6 V, 0.5 to 0.85 A for 12 us, drives Cu2O discs of that row", "ROM.md, MATRIX.md"),
       ("ROM column select", 64, "push-pull voltage line, as above", "ROM.md, MATRIX.md"),
       ("ROM restore (set)", 64, "1.0 A for 12 us in the one-turn set winding of a row", "ROM.md")]
with open(f"{out}/drivers.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "name", "group", "stage", "source"])
    k = 0
    for name, n, st, src in drv:
        for j in range(n): w.writerow([k, f"{name} {j}", name, st, src]); k += 1
ndrv = k
cpu_cs = list(csv.DictReader(open(os.path.join(ROOT, "cad", "cpu", "out", "cpu_clock_strings.csv"))))
strings = []
for pfx in ("cpu", "memsel", "memout"):
    p = os.path.join(ROOT, "cad", "cpu", "out", f"{pfx}_clock_strings.csv")
    if os.path.exists(p):
        for r in csv.DictReader(open(p)): strings.append((pfx, int(r["level"]), r["phase"], int(r["cores"]), int(r["turns_each"])))
_n0 = strings[0][4]; strings.append(("rom-S0", 0, "A", 256, _n0)); strings.append(("ram-sense", 0, "A", 40, _n0))      # rope and RAM cores are driven by select, set and information lines, not the logic clock
with open(f"{out}/clock_boards.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "block", "level", "phase", "cores", "turns_each", "mA_per_string_nominal", "driver"])
    for k, (b, lv, ph, n, n0) in enumerate(strings):
        i_ma = 5100 / n0     # 45 units = 5.1 At per string; series resistor from a 100 V rail (92 V across it), see cpu_summary.md "Clock strings and drivers"
        w.writerow([k, b, lv, ph, n, n0, f"{i_ma:.0f}", (f"choke {min(3.5, max(1.5, (3500 - 35.7 * (n - 14)) / 1000)):.1f} mH + rectifier disc from the 60 V peak 17.9 kHz sine bus, about {0.021 * n:.1f} W average (sinedrv.rs; placeholder)" if n0 == 29 else f"{92000 / i_ma:.0f} ohm series resistor from a 100 V rail (clockdrv.rs model; placeholder)")])
nclk = len(strings)

# ------------------------------------------------------------ assembly envelope (boxes), mm
def read_n(p):
    import json
    return json.load(open(os.path.join(ROOT, "cad", "cpu", "out", p)))["nplates"]
cpu_pl, sel_pl, out_pl = read_n("cpu_placement.json"), read_n("memsel_placement.json"), read_n("memout_placement.json")
PL = 245 + 0.0
parts = [("CPU stack", PL, PL, cpu_pl * 14 + 3 + 28), ("memsel (address decode) stack", PL, PL, sel_pl * 14 + 3 + 28), ("memout (read-out) stack", PL, PL, out_pl * 14 + 3 + 28),
         ("ROM rope stack (16 groups + S0 plate)", PL, PL, 17 * ROM_PITCH + 3 + 28), ("RAM stack (select, 8 planes, sense chains)", PL, PL, 10 * STACK_PITCH + 3 + 28),
         ("line-driver board", 480, 300, 60), ("clock-driver board", 600, 700, 60)]
gap = 60.0
pos = [(0, 0), (PL + gap, 0), (2 * (PL + gap), 0), (0, PL + gap), (PL + gap, PL + gap), (0, 2 * (PL + gap)), (480 + gap, 2 * (PL + gap))]
with open(f"{out}/assembly.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["part", "x_mm", "y_mm", "dx_mm", "dy_mm", "dz_mm"])
    for (n, dx, dy, dz), (x, y) in zip(parts, pos): w.writerow([n, f"{x:.0f}", f"{y:.0f}", f"{dx:.0f}", f"{dy:.0f}", f"{dz:.0f}"])

ncore = Counter(r[2] for r in rows_rom + rows_ram)
S = []
S.append("# Memory-side build data\n")
S.append(f"ROM image: `{os.path.basename(img)}` (a sample: the shop mock, not final firmware). Cores: {dict(ncore)}.\n")
S.append("| part | cores | notes |\n|---|---|---|")
S.append(f"| ROM rope cores | {ncore['ROPE']} | 16 plates (sense groups) of 16 x 16; word = (row r, column c) of the 64 x 64 select matrix, group = c / 4; word map equals `rom_word` in netlist_sim (bijection checked) |")
S.append(f"| ROM S0 cores | {ncore['S0']} | one plate, 16 groups x 16 bits, {S0_N} turns each |")
S.append(f"| RAM select cores | {ncore['SEL']} | plate 0; windings row {RS_N}, column {RC_N}, bias {RB_N}, output {RO_N} |")
S.append(f"| RAM memory cores | {ncore['MEM']} | plates 1 to 8, same (x, y) as the select core above them |")
S.append(f"| RAM sense chain cores | {ncore['SENSE']} | plate 9, 8 chains of 5 |")
S.append("")
S.append(f"* **Rope threading:** 256 sense wires (16 groups x 16 bits), {total_pass} needle passes through cores (ones in the image) of 65,536 bit positions ({100 * total_pass / 65536:.0f} percent), most threaded wire passes {max_ones} cores (limit from ROM.md: nu <= 255 -> {'OK' if max_ones <= 255 else 'EXCEEDED'}). Each wire is a serpentine over its plate, {N * N * PITCH + 150:.0f} mm; rope wire total {rope_wire_m:.0f} m.")
S.append(f"* **ROM select:** 4,096 Cu2O discs (0.5 to 1 cm2) on 16 disc boards, one per rope plate, 8 mm above it (pitch {ROM_PITCH:.0f} mm); row lines are 64 vertical bars through all 16 plates, column lines 4 per plate. `rom_discs.csv`.")
S.append(f"* **RAM wires** ({ram_wire_m:.0f} m, `ram_wires.csv`): word loops 256, row and column windings 32, bias 1, sense 8, information 16. Anticoincidence select: no discs (RAM_LSM.md).")
S.append(f"* **Drivers:** {ndrv} line drivers (RAM 48, ROM select 128, ROM restore 64); only the power stages are on the driver board, the decode cores are in the memsel block. **Clock:** {nclk} clock strings (one per level and block, plus the 256 ROM S0 cores and the 40 RAM sense-chain cores), each wanting a driver of about 0.5 A. Power stages and clock drivers are placeholders, not designs.")
S.append("")
S.append("## Assembly envelope (boxes, mm)\n| part | x | y | size x | size y | size z |\n|---|---|---|---|---|---|")
for (n, dx, dy, dz), (x, y) in zip(parts, pos): S.append(f"| {n} | {x:.0f} | {y:.0f} | {dx:.0f} | {dy:.0f} | {dz:.0f} |")
W_, D_ = 3 * PL + 2 * gap, 2 * (PL + gap) + 700
S.append(f"\nFloor plan about {W_:.0f} x {D_:.0f} mm, highest stack {max(p[3] for p in parts):.0f} mm.")
open(f"{out}/summary.md", "w").write("\n".join(S) + "\n")
print("\n".join(S))
