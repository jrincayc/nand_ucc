# Expanded plans (test format)

One command per line. Coordinates are in the part script's frame, mm.
Cutting commands define the volume removed; `tools/verify_plan.py` subtracts them from the stock
and compares the result with the geometry script. Other commands are NOT verified.

    STOCK ROD axis z0 diameter length          STOCK BOX x0 y0 z0 dx dy dz
    SET n machine | HOLD fixture where | LOCATE what how | TOOL name
    TURN z0 z1 d        remove everything outside diameter d, z0..z1 (axis z)
    FACE z0 z1          remove everything from z0 to z1
    BORE axis x y z diameter length            (also drills and reams)
    CHAM z d c way      45 degree chamfer; way = up, down, mouth or mouth.end
    LAP z0 z1 d limits  lap to diameter d (counts as removal)
    BOX x0 y0 z0 dx dy dz                      slot, step or planed layer
    PRISM x0 x1 y z y z ...                    section in y-z, swept along x
    THREAD, HT, SCRAPE, CHECK                  process steps with acceptance limits

Passes, feeds, speeds and tool paths come from RULES.md, once for all parts.

Further commands: `FRAME axis ox oy oz` (axis and origin for TURN, FACE, CHAM, PROFILE, CROWN,
THREADCUT); `AT axis a,b,c OP...` (repeat at angles); `POLY axis t0 t1 u v...`; `KEEP z0 z1 u v...` (sawing an outline: remove everything outside the polygon in x-y, between z0 and z1); `BOREV`; `ARCSLOT`;
`SPIRALSLOT`; `STOCK TUBE axis z0 od id length`; `GEAR module teeth z0 width` (form-cut
every tooth space, one tooth centred on +x); `STOCK CYL axis x y z d l`; `CROWN`; `THREADCUT`.
