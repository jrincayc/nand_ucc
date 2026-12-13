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
