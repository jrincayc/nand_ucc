#!/usr/bin/env python3
"""Sliding-gear cluster layout: each driven cluster slides on its shaft; fixed drivers sit at a coarser pitch than the cluster,
so exactly one driven gear is in line with its driver at each shift position. Prints axial gaps for every position."""
def layout(name, width, drv0, drv_pitch, clu0, clu_pitch, n, flange=6, limit=None):
    print(f"{name}: width {width}, drivers at {[drv0+drv_pitch*k for k in range(n)]}, cluster at {[clu0+clu_pitch*k for k in range(n)]}")
    worst = 1e9
    for sel in range(n):
        s = (drv0+drv_pitch*sel)-(clu0+clu_pitch*sel)
        gaps = []
        for k in range(n):
            if k == sel:
                continue
            off = abs((clu0+clu_pitch*k+s)-(drv0+drv_pitch*k))
            gaps.append(off-width)                    # axial gap between the gear faces of the pair that must stay apart
            # also the driven gear k against the other drivers j != k (different pitch circles on a shared shaft only if same shaft)
        worst = min(worst, min(gaps))
        end = clu0+clu_pitch*(n-1)+width+s
        print(f"  select {sel}: shift {s:+.0f}, smallest face gap {min(gaps):.0f}, cluster ends z {end:.0f}, flange to z {end+flange:.0f}")
    print(f"  total travel {(drv_pitch-clu_pitch)*(n-1):.0f}, worst gap {worst:.0f}")
layout("thread stage A (S1 drivers, S2 cluster)", 12, 314, 40, 314, 26, 3)
layout("thread stage B (S2 drivers, S3 cluster)", 12, 422, 40, 422, 26, 2)
layout("spindle drive (countershaft drivers, jackshaft cluster)", 20, 220, 56, 220, 34, 2)

# ---- double mesh during a shift (README step 128).  The pitches above are the first layout; these are the drawn ones (gearbox.py, spindle_drive.py).
import math
def mesh_turn(prev, zp, zn, phi):
    """as gearbox.mesh_turn: angle of the driven gear whose teeth sit in the driver's gaps; phi: direction of the line of centres"""
    return phi+180+(360/zn)*(0.5+((phi-prev)/(360/zp)) % 1)
def double_mesh(name, width, drv_pitch, clu_pitch, phi, old, new):
    """travel with both pairs in mesh, and the driver angles (one turn, all drivers and cluster gears keyed with a tooth on +x) where both pairs fit at once"""
    travel = drv_pitch-clu_pitch; first = drv_pitch-clu_pitch-width; both = width-max(0, first)
    def misfit(a):                      # of the new pair, in tooth pitches, when the old pair fits
        per = 360/new[1]; r = ((mesh_turn(a, *old, phi)-mesh_turn(a, *new, phi)) % per)/per
        return r-1 if r > 0.5 else r
    N = 72000; f = [misfit(360*i/N) for i in range(N+1)]
    at = [360*i/N for i in range(N) if abs(f[i]) < 0.25 and (f[i] == 0 or f[i]*f[i+1] < 0)]
    gaps = [q-p for p, q in zip(at, at[1:]+[at[0]+360])]
    print(f"{name} {old[0]}:{old[1]} -> {new[0]}:{new[1]}: both pairs in mesh for {both:.0f} of {travel:.0f} mm; they line up at {len(at)} driver angles per turn, {min(gaps):.1f} to {max(gaps):.1f} degrees apart")
print()
S1, S2, S3, J, C = (-72, -65.5), (-72, -160), (0, -160), (300, -100), (396, -100)
way = lambda p, q: math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))
for o, n in (((63, 63), (54, 72)), ((54, 72), (77, 49))): double_mesh("thread stage A", 12, 42, 28, way(S1, S2), o, n)
double_mesh("thread stage B", 12, 28, 14, way(S2, S3), (48, 48), (32, 64))
double_mesh("spindle drive ", 20, 44, 22, way(C, J), (48, 48), (24, 72))
