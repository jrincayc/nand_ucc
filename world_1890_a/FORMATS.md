# File formats (draft)

- `parts/NAME.scad`: geometry. Named parameters first; shared shapes from `lib/features.scad`.
  Threads on turned parts are called out in the specification, not modelled
  (the lead screw, whose thread is the part, is the exception).
- `spec/NAME.txt`: one `KEY value` per line. MAT, HT (heat treatment), FIN (finish, Ra um),
  CD (critical dimension and tolerance), TH (thread), NOTE.
- `plans/NAME.txt`: STOCK, then SET n (machine, holding), operation lines, CHK lines.
  Operations: FACE TURN BORE DRILL TAP THREAD CHAMF PART GEAR CBORE PLANE DOVE SLOT SCRAPE LAP PICKUP.
  `d` diameter, `z`/`x` positions in mm in the geometry script's frame.
- Comments start with `#` (plans, specs) or `//` (scripts). They are not counted as heritable bits.
