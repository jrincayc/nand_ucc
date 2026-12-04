| Kind | Part | Raw bytes | LZMA2 bits |
|---|---|---|---|
| geometry, OpenSCAD | spindle | 842 | 3360 |
| geometry, OpenSCAD | cross_slide | 947 | 3512 |
| geometry, OpenSCAD | lead_screw | 403 | 2008 |
| geometry, OpenSCAD | **mean, each file alone** | 730 | 2960 |
| geometry, OpenSCAD | **mean, combined** | | 2378 |
| geometry, CadQuery | spindle | 1053 | 3488 |
| geometry, CadQuery | cross_slide | 1029 | 3448 |
| geometry, CadQuery | lead_screw | 379 | 1792 |
| geometry, CadQuery | **mean, each file alone** | 820 | 2909 |
| geometry, CadQuery | **mean, combined** | | 2413 |
| specification | spindle | 373 | 2024 |
| specification | cross_slide | 409 | 2352 |
| specification | lead_screw | 273 | 1720 |
| specification | **mean, each file alone** | 351 | 2032 |
| specification | **mean, combined** | | 1640 |
| process plan | spindle | 1023 | 4664 |
| process plan | cross_slide | 775 | 3952 |
| process plan | lead_screw | 816 | 3904 |
| process plan | **mean, each file alone** | 871 | 4173 |
| process plan | **mean, combined** | | 3410 |

OpenSCAD: shared library 1366 bytes, 5384 bits; library plus 3 parts together 11384 bits
CadQuery: shared library 1512 bytes, 5792 bits; library plus 3 parts together 12048 bits

## All 46 CadQuery part types with plans

| Kind | mean, each alone | mean, combined |
|---|---|---|
| geometry | 1776 | 782 |
| specification | 954 | 376 |
| process plan | 1640 | 693 |

Assembly scripts (including their checks): 31336 bits
CadQuery shared libraries: 6888 bits

## Expanded plans (all parts)

| Set | Plan | mean alone | mean combined | mean given own geometry |
|---|---|---|---|---|
| all 46 | terse | 1640 | 693 | 1385 |
| all 46 | expanded | 2797 | 1220 | 2484 |
| first 3 | terse | 2717 | 2274 | 2368 |
| first 3 | expanded | 5154 | 4277 | 4712 |
| other 43 | terse | 1564 | 648 | 1317 |
| other 43 | expanded | 2632 | 1100 | 2329 |

All expanded plans, given all geometry scripts: 1195 bits per part
LOCATE and CHECK lines, first 3, combined: 957 bits per part
LOCATE and CHECK lines, all 46, combined: 270 bits per part
Shared rules (draft): 6144 bits
