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
| process plan | lead_screw | 818 | 3904 |
| process plan | **mean, each file alone** | 872 | 4173 |
| process plan | **mean, combined** | | 3416 |

OpenSCAD: shared library 1366 bytes, 5384 bits; library plus 3 parts together 11384 bits
CadQuery: shared library 1512 bytes, 5792 bits; library plus 3 parts together 12048 bits

## All 46 CadQuery part types

| Kind | mean, each alone | mean, combined |
|---|---|---|
| geometry | 1775 | 782 |
| specification | 954 | 376 |
| process plan | 1639 | 692 |

Assembly scripts (including their checks): 25520 bits
CadQuery shared libraries: 6888 bits

## Expanded-plan test

| Part | terse plan | expanded plan | terse, given geometry | expanded, given geometry |
|---|---|---|---|---|
| spindle | 4664 | 6936 | 4128 | 6352 |
| coupling | 1272 | 2520 | 1072 | 2240 |
| saddle | 2216 | 5696 | 1904 | 5224 |
| **mean** | 2717 | 5050 | 2368 | 4605 |

Three plans compressed together, per plan: terse 2274, expanded 4181
Shared rules (draft): 3672 bits
