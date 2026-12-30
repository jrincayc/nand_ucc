"""Consequences of each matrix design for the whole machine (clock energy, power, string length). Reads results/matrix.csv.
Energy per core flip E = clock mmf x core flux (the string carries the clock mmf while the core flips); P = E x clocked cores / 56 us (all clocked cores flip once per cycle);
NMAX = floor(0.8 x 9 us x 92 V / (N0 x flux)) cores per series-resistor string at a 100 V rail (sim/src/clockdrv.rs; N0 = turns at 0.4 A).
Usage: python3 core_profiles.py [CLOCKED_CORES=6899]"""
import csv, sys, math
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6899
rows = [r for r in csv.DictReader(open('results/matrix.csv')) if r['status'] in ('WORKS', 'WORKS OVER RATING', 'MARGINAL') and 'Galena' not in r['diode']]
era = lambda d: '1890 (Cu2O)' if 'Cu2O' in d else 'later (Ge/Si)'
print('| core | diode | status | z | turns N0/N1/N2/Ni | clock At | flux uWb | E per flip uJ | machine kW | cores per string at 100 V | loop A (rating) |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
for r in sorted(rows, key=lambda r: float(r['clock_At']) * float(r['flux_uWb'])):
    at, fl, n0 = float(r['clock_At']), float(r['flux_uWb']), float(r['N0_turns_at_0.4A'])
    e = at * fl; p = e * 1e-6 * N / 56e-6 / 1000
    nmax = max(1, int(0.8 * 9 * 92 / (n0 * fl)))
    print(f"| {r['core']} | {r['diode']} ({era(r['diode'])}) | {r['status']} | {r['z']} | {n0:.0f}/{r['N1']}/{r['N2']}/{r['Ni']} | {at:.1f} | {fl} | {e:.0f} | {p:.1f} | {nmax} | {r['peak_loop_A']} ({r['diode_rating_A']}) |")
print(f"\nreference: the 'book' profile of the CPU CAD: flux 0.32 uWb, clock 5.1 At, 29 turns: E = {5.1*0.32:.1f} uJ, {5.1*0.32e-6*N/56e-6/1000:.2f} kW, 70 cores per string (not in the matrix: the matrix has no core below flux 2.3 uWb).")
