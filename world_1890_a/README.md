# World_1890-A lathe pilot: first pass (for review)

Spec: `LATHE_PILOT_SPEC.md` (v0.5). Samples: spindle, cross slide, lead screw
(`parts/`, `spec/`, `plans/`). Also `PARTS.md`, `MACHINES.md`, `FORMATS.md`, `MEASUREMENTS.md`.
Reproduce the counts with `python3 tools/measure.py`.

## Checks run (OpenSCAD 2021.01)

- Spindle and cross slide render as simple solids.
- Lead screw: renders at full length with 12 points per turn, and a 100 mm length with 48.
  Full length at 48 did not finish in about 10 minutes and was killed.
- Not checked: fits against mating parts (none exist yet), tolerances, tool access,
  stiffness, or whether the plans are workable in a shop. Plans were reviewed by hand only.

## What the samples suggest, tentatively

- Geometry: about 2,400 to 3,000 bits per part, against 1,000 assumed.
- Process plans: about 3,300 to 4,100 bits, against 1,170.
- Specifications (not priced in the estimate): about 1,700 to 2,100 bits.
- Draft part list: 101 types against about 60.

Do not extrapolate yet: three parts, probably more complex than average, written by hand
without any effort to share structure. The list is a brainstorm.

## Open design points

- All spindle dimensions are provisional until headstock, bearings and chuck exist.
- Chuck actuation that leaves the 26 mm bore clear is not designed.
- The lead-screw plan depends on a thread-trim slide that is not designed.
- The lapping nut and split sleeve need geometry and plans.
- Scraping and lapping assume a touch-guided manipulator that does not exist yet.

## CadQuery comparison (`cadquery/`, CadQuery 2.8.0)

Same three parts, dimensions and parameter names. Geometry bits per part: 2,728 vs 2,960
(each file alone), 2,242 vs 2,378 (combined). Including each shared library: 11,536 vs
11,384 for library plus three parts. No difference that matters at this sample size.

Check (`cd cadquery; python check.py`): spindle and cross slide volumes agree with OpenSCAD
within 0.1 %; the full lead screw is a valid single solid within 0.2 % of the analytic volume.
Volume and validity checks would not catch every misplaced feature.
