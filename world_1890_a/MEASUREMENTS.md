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

## All 72 CadQuery part types with plans

| Kind | mean, each alone | mean, combined |
|---|---|---|
| geometry | 1696 | 701 |
| specification | 958 | 345 |
| process plan | 1482 | 560 |

Assembly scripts (including their checks): 50904 bits
CadQuery shared libraries: 9360 bits

## Expanded plans (all parts)

| Set | Plan | mean alone | mean combined | mean given own geometry |
|---|---|---|---|---|
| all 72 | terse | 1482 | 560 | 1245 |
| all 72 | expanded | 2648 | 1048 | 2346 |
| first 3 | terse | 2789 | 2349 | 2448 |
| first 3 | expanded | 5248 | 4373 | 4802 |
| other 69 | terse | 1425 | 526 | 1192 |
| other 69 | expanded | 2535 | 965 | 2239 |

All expanded plans, given all geometry scripts: 1028 bits per part
LOCATE and CHECK lines, first 3, combined: 960 bits per part
LOCATE and CHECK lines, all 72, combined: 231 bits per part
Shared rules (draft): 6544 bits
