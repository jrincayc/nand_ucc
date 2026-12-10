| Kind | Part | Raw bytes | LZMA2 bits |
|---|---|---|---|
| geometry, OpenSCAD | spindle | 842 | 3360 |
| geometry, OpenSCAD | cross_slide | 947 | 3512 |
| geometry, OpenSCAD | lead_screw | 403 | 2008 |
| geometry, OpenSCAD | **mean, each file alone** | 730 | 2960 |
| geometry, OpenSCAD | **mean, combined** | | 2378 |
| geometry, CadQuery | spindle | 1053 | 3488 |
| geometry, CadQuery | cross_slide | 1029 | 3448 |
| geometry, CadQuery | lead_screw | 379 | 1784 |
| geometry, CadQuery | **mean, each file alone** | 820 | 2906 |
| geometry, CadQuery | **mean, combined** | | 2410 |
| specification | spindle | 373 | 2024 |
| specification | cross_slide | 409 | 2352 |
| specification | lead_screw | 334 | 2096 |
| specification | **mean, each file alone** | 372 | 2157 |
| specification | **mean, combined** | | 1741 |
| process plan | spindle | 1068 | 4880 |
| process plan | cross_slide | 775 | 3952 |
| process plan | lead_screw | 818 | 3800 |
| process plan | **mean, each file alone** | 887 | 4210 |
| process plan | **mean, combined** | | 3464 |

OpenSCAD: shared library 1366 bytes, 5384 bits; library plus 3 parts together 11384 bits
CadQuery: shared library 1512 bytes, 5792 bits; library plus 3 parts together 12040 bits

## All 84 CadQuery part types with plans

| Kind | mean, each alone | mean, combined |
|---|---|---|
| geometry | 1727 | 705 |
| specification | 1026 | 374 |
| process plan | 1471 | 545 |

Assembly scripts (including their checks): 64232 bits
CadQuery shared libraries: 9360 bits

## Expanded plans (all parts)

| Set | Plan | mean alone | mean combined | mean given own geometry |
|---|---|---|---|---|
| all 84 | terse | 1471 | 545 | 1230 |
| all 84 | expanded | 2597 | 1005 | 2295 |
| first 3 | terse | 2885 | 2416 | 2536 |
| first 3 | expanded | 5394 | 4469 | 4944 |
| other 81 | terse | 1418 | 516 | 1181 |
| other 81 | expanded | 2494 | 931 | 2197 |

All expanded plans, given all geometry scripts: 988 bits per part
LOCATE and CHECK lines, first 3, combined: 997 bits per part
LOCATE and CHECK lines, all 84, combined: 220 bits per part
Shared rules (draft): 6544 bits
