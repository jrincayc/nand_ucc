| Kind | Part | Raw bytes | LZMA2 bits |
|---|---|---|---|
| geometry, OpenSCAD | spindle | 842 | 3360 |
| geometry, OpenSCAD | cross_slide | 947 | 3512 |
| geometry, OpenSCAD | lead_screw | 403 | 2008 |
| geometry, OpenSCAD | **mean, each file alone** | 730 | 2960 |
| geometry, OpenSCAD | **mean, combined** | | 2378 |
| geometry, CadQuery | spindle | 907 | 3216 |
| geometry, CadQuery | cross_slide | 986 | 3296 |
| geometry, CadQuery | lead_screw | 379 | 1792 |
| geometry, CadQuery | **mean, each file alone** | 757 | 2768 |
| geometry, CadQuery | **mean, combined** | | 2272 |
| specification | spindle | 373 | 2024 |
| specification | cross_slide | 388 | 2248 |
| specification | lead_screw | 273 | 1720 |
| specification | **mean, each file alone** | 344 | 1997 |
| specification | **mean, combined** | | 1602 |
| process plan | spindle | 1059 | 4792 |
| process plan | cross_slide | 759 | 3848 |
| process plan | lead_screw | 818 | 3904 |
| process plan | **mean, each file alone** | 878 | 4181 |
| process plan | **mean, combined** | | 3424 |

OpenSCAD: shared library 1366 bytes, 5384 bits; library plus 3 parts together 11384 bits
CadQuery: shared library 1512 bytes, 5792 bits; library plus 3 parts together 11672 bits

## All 19 CadQuery part types

| Kind | mean, each alone | mean, combined |
|---|---|---|
| geometry | 2072 | 1106 |
| specification | 1184 | 580 |
| process plan | 2000 | 1084 |

Assembly script (headstock and chuck): 9840 bits
