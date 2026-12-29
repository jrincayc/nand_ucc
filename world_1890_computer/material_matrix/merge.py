"""Merge the search runs into results/matrix.csv: for every core/diode pair keep the best status over the runs
(rank WORKS > WORKS OVER RATING > MARGINAL > R0 ONLY > the corner-only statuses > NONE FOUND; ties keep the earlier run).
Runs: A = turn scales 1,2,4 (7 diodes); C = scales 1,2,4 for the 2 cm2 Cu2O disc; B = scales 8,16 (all diodes);
D = the six cores with a threshold or switching constant above the demo core, turn scales 2,4,8,16, loop L and R matched to the core energy (MM_LRULE=1).
All runs use the demo's L = 70 uH x s^2 and R = 2.8 ohm x s^2 except D, where both are also multiplied by kappa = (0.21 At / F0) x (flux / 4.608 uWb).
Usage: python3 merge.py"""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
RANK = {'WORKS': 6, 'WORKS OVER RATING': 5, 'MARGINAL': 4, 'R0 ONLY': 3, 'MARGINAL (corners only)': 2, 'R0 ONLY (corners)': 1, 'NONE FOUND': 0}
best, order, tried, hdr = {}, [], {}, None
for run in ('A', 'C', 'B', 'D'):
    p = os.path.join(HERE, 'results', 'run' + run, 'matrix.csv')
    if not os.path.exists(p):
        continue
    for r in csv.DictReader(open(p)):
        hdr = hdr or list(r.keys())
        k = (r['core'], r['diode'])
        if k not in best:
            order.append(k)
        tried[k] = tried.get(k, 0) + int(r['designs_tried'] or 0)
        if k not in best or RANK[r['status']] > RANK[best[k][1]['status']]:
            best[k] = (run, r)
with open(os.path.join(HERE, 'results', 'matrix.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(hdr + ['search_run', 'loop_L_uH', 'loop_Rt_ohm'])
    for k in order:
        run, r = best[k]
        r = dict(r); r['designs_tried'] = tried[k]
        L = Rt = ''
        if r['turn_scale']:
            s2 = float(r['turn_scale']) ** 2
            kappa = (0.21 / float(r['F0_At'])) * (float(r['flux_uWb']) / 4.608) if run == 'D' else 1.0
            L, Rt = f'{70 * s2 * kappa:.4g}', f'{2.7 * s2 * kappa:.4g}'
        w.writerow([r[h] for h in hdr] + [run, L, Rt])
print('merged', len(order), 'pairs')
