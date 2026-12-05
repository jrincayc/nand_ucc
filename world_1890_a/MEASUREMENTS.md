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
| process plan | spindle | 1068 | 4880 |
| process plan | cross_slide | 775 | 3952 |
| process plan | lead_screw | 816 | 3904 |
| process plan | **mean, each file alone** | 886 | 4245 |
| process plan | **mean, combined** | | 3474 |

OpenSCAD: shared library 1366 bytes, 5384 bits; library plus 3 parts together 11384 bits
CadQuery: shared library 1512 bytes, 5792 bits; library plus 3 parts together 12048 bits

## All 61 CadQuery part types with plans

| Kind | mean, each alone | mean, combined |
|---|---|---|
| geometry | 1676 | 698 |
| specification | 952 | 352 |
| process plan | 1548 | 612 |

Assembly scripts (including their checks): 33720 bits
CadQuery shared libraries: 6888 bits

## Expanded plans (all parts)

| Set | Plan | mean alone | mean combined | mean given own geometry |
|---|---|---|---|---|
| all 61 | terse | 1548 | 612 | 1307 |
| all 61 | expanded | 2740 | 1131 | 2436 |
| first 3 | terse | 2789 | 2349 | 2448 |
| first 3 | expanded | 5248 | 4373 | 4802 |
| other 58 | terse | 1484 | 575 | 1248 |
| other 58 | expanded | 2610 | 1039 | 2314 |

All expanded plans, given all geometry scripts: 1110 bits per part
LOCATE and CHECK lines, first 3, combined: 960 bits per part
LOCATE and CHECK lines, all 61, combined: 242 bits per part
Shared rules (draft): 6144 bits
