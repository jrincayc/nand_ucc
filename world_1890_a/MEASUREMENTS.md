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
CadQuery: shared library 1686 bytes, 6304 bits; library plus 3 parts together 12536 bits

## All 206 CadQuery part types with plans

| Kind | mean, each alone | mean, combined |
|---|---|---|
| geometry | 1509 | 545 |
| specification | 1091 | 393 |
| process plan | 1213 | 403 |

Assembly scripts (including their checks): 89464 bits
CadQuery shared libraries: 12200 bits

## Expanded plans (all parts)

| Set | Plan | mean alone | mean combined | mean given own geometry |
|---|---|---|---|---|
| all 206 | terse | 1213 | 403 | 1004 |
| all 206 | expanded | 2409 | 960 | 2139 |
| first 3 | terse | 2885 | 2416 | 2536 |
| first 3 | expanded | 5800 | 4861 | 5330 |
| other 203 | terse | 1188 | 389 | 982 |
| other 203 | expanded | 2359 | 927 | 2092 |

All expanded plans, given all geometry scripts: 954 bits per part
LOCATE and CHECK lines, first 3, combined: 1024 bits per part
LOCATE and CHECK lines, all 206, combined: 154 bits per part
Shared rules (draft): 6544 bits
