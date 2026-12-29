"""Markdown tables for MATERIAL_MATRIX.md from params/*.csv and results/matrix.csv (writes results/tables.md).
Usage: python3 make_tables.py"""
import csv, os, math

HERE = os.path.dirname(os.path.abspath(__file__))

def rd(p):
    rows = []
    hdr = None
    for line in open(os.path.join(HERE, p)):
        l = line.strip()
        if not l or l.startswith('#'):
            continue
        f = [x.strip() for x in l.split(',')]
        if hdr is None:
            hdr = f
            continue
        rows.append(dict(zip(hdr, f[:len(hdr) - 1] + [';'.join(f[len(hdr) - 1:])])))
    return rows

cores, diodes = rd('params/cores.csv'), rd('params/diodes.csv')
res = list(csv.DictReader(open(os.path.join(HERE, 'results/matrix.csv'))))
out = []

# --- core parameter table
out.append('### Core parameters\n')
out.append('| core | Bs (T) | F0 (A/m) | Sw used (A/m.us) | S | rho (uOhm.cm) | t (um) | reference core: section (mm2), path (mm), F0 (At), Gs (At.us) |')
out.append('|---|---|---|---|---|---|---|---|')
for c in cores:
    bs, f0, sww, sq, rho, t, fl, pm = (float(c[k]) for k in ('Bs_T', 'F0_Apm', 'Sw_wall_Apm_us', 'squareness', 'rho_uOhmcm', 'thick_um', 'flux_uWb', 'path_mm'))
    eddy = bs * (t * 1e-6) ** 2 / (8 * rho * 1e-8) * 1e6 if t > 0 and rho > 0 else 0.0
    sw = max(sww, eddy)
    area = fl * 1e-6 / (2 * bs) * 1e6
    path = pm if pm > 0 else 7.85 * math.sqrt(area)
    path = max(path, 16.0)
    out.append(f'| {c["name"]} | {bs:g} | {f0:g} | {sw:.1f} | {sq:g} | {rho:g} | {t:g} | {area:.1f}, {path:.1f}, {f0 * path * 1e-3:.3f}, {sw * path * 1e-3:.3f} |')
out.append('')
out.append('Basis of each row:\n')
for c in cores:
    out.append(f'* **{c["name"]}**: {c["basis"]}')
out.append('')

# --- diode parameter table
out.append('### Diode parameters\n')
out.append('| diode | model | parameters | reverse | capacitance | rating (A) |')
out.append('|---|---|---|---|---|---|')
for d in diodes:
    k = d['kind']
    if k == 'shockley':
        par = f'n {d["n"]}, Is {d["Is_A"]} A, Rs {d["Rs_ohm"]} ohm'
        rev, cap = f'{float(d["Rrev"]):g} ohm per diode', f'{d["cap"]} pF per diode'
    elif k == 'bookge':
        par = 'book table: 0.31 V at 1 mA, 0.45 at 10 mA, 0.58 at 37 mA, 0.75 at 83 mA, 0.92 at 165 mA, 1.3 at 0.5 A, 1.6 at 1 A'
        rev, cap = f'{float(d["Rrev"]):g} ohm per diode', f'{d["cap"]} pF'
    elif k == 'cuox':
        par = f'vk {d["vk_V"]} V, {d["rs_ohmcm2"]} ohm.cm2 slope, area {d["area_cm2"]} cm2'
        rev, cap = f'{float(d["Rrev"]):g} ohm.cm2 (= {float(d["Rrev"]) / float(d["area_cm2"]):.0f} ohm)', f'{d["cap"]} uF/cm2 (= {float(d["cap"]) * float(d["area_cm2"]) * 1e6 / 1e3:.1f} nF)'
    else:
        par, rev, cap = 'no forward drop (1 mohm)', f'{float(d["Rrev"]):g} ohm', 'none'
    out.append(f'| {d["name"]} | {k} | {par} | {rev} | {cap} | {d["rating_A"]} |')
out.append('')
out.append('Basis of each row:\n')
for d in diodes:
    out.append(f'* **{d["name"]}**: {d["basis"]}')
out.append('')

# --- matrix grid
short = {'WORKS': 'WORKS', 'WORKS OVER RATING': 'works, over rating', 'MARGINAL': 'marginal', 'MARGINAL (corners only)': 'marginal (corners only)', 'R0 ONLY': 'rung 0 only', 'R0 ONLY (corners)': 'rung 0 only (corners)', 'NONE FOUND': 'None found'}
dn = [d['name'] for d in diodes]
out.append('### Result matrix (rows: core, columns: diode)\n')
out.append('| core | ' + ' | '.join(n.replace(' (SIMULATION ONLY)', ' (sim only)') for n in dn) + ' |')
out.append('|---|' + '---|' * len(dn))
for c in cores:
    cells = []
    for d in dn:
        r = next((x for x in res if x['core'] == c['name'] and x['diode'] == d), None)
        t = short.get(r['status'], r['status']) if r else 'not run'
        if r and r['builds'] and min(int(r['R0_builds_ok']), int(r['R1_builds_ok'])) < int(r['builds']) and r['status'].startswith('WORKS'):
            t += f' ({min(int(r["R0_builds_ok"]), int(r["R1_builds_ok"]))}/{r["builds"]} builds)'
        cells.append(t)
    out.append(f'| {c["name"]} | ' + ' | '.join(cells) + ' |')
out.append('')

# --- design table
out.append('### Best design found for each pair that is not "None found"\n')
out.append('| core | diode | status | diodes per loop | N1/N2/Ni | loop L (uH), Rt (ohm) | clock (At) | N0 at 0.4 A | core size z, phase (us) | R0 / R1 builds ok | worst ONE, ZERO (R0 / R1) | peak loop A (rating) |')
out.append('|---|---|---|---|---|---|---|---|---|---|---|---|')
for r in res:
    if r['status'] == 'NONE FOUND':
        continue
    b = f'{r["R0_builds_ok"]}/{r["builds"]} , {r["R1_builds_ok"]}/{r["builds"]}' if r['builds'] else 'corners only'
    w = f'{r["R0_one_min"]}, {r["R0_zero_max"]} / {r["R1_one_min"]}, {r["R1_zero_max"]}' if r['builds'] else ''
    out.append(f'| {r["core"]} | {r["diode"]} | {r["status"]} | {r["diodes_per_loop"]} | {r["N1"]}/{r["N2"]}/{r["Ni"]} | {r["loop_L_uH"]}, {r["loop_Rt_ohm"]} | {r["clock_At"]} | {r["N0_turns_at_0.4A"]} | {r["z"]}, {r["phase_us"]} | {b} | {w} | {r["peak_loop_A"]} ({r["diode_rating_A"]}) |')
out.append('')
open(os.path.join(HERE, 'results/tables.md'), 'w').write('\n'.join(out))
print('wrote results/tables.md,', len(res), 'pairs')
