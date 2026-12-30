"""Paper tape reader and punch (TAPE_MACHINE.md).  Run: python3 tape_machine.py [outdir]  (needs cadquery).
Axes: X along the tape (feed direction +X), Y across the tape, Z up.  All dimensions mm.
Documented: row pitch 2.54 (10 rows per inch), 8 data tracks, tape 25.4 wide (MATERIALS_1890.md, TAPE_MACHINE.md).
CHOICES (not tested): paper 0.10 thick, hole sizes (the common 7-bit/8-bit tape sizes), finger and drum sizes, frame."""
import sys, os, math
import cadquery as cq
PITCH = 2.54; TAPE_W = 25.4; TAPE_T = 0.10
DATA_D = 1.83; FEED_D = 1.17
TRACKS = [(-3.5 + i) * PITCH for i in range(8)]          # y of the 8 data tracks: -8.89 .. +8.89
FEED_Y = 0.0; FEED_DX = PITCH / 2                        # feed hole on the centre line, half a row along the tape (no overlap with data holes)
DRUM_PINS = 10; DRUM_D = DRUM_PINS * PITCH / math.pi     # 8.09
PIN_D = 1.0
def tape(rows=(0b10110010, 0b01001101, 0b11110000, 0b00001111), n=6):
    """a short piece with a few punched rows; rows x = k * PITCH; feed holes at (k + 1/2) * PITCH."""
    L = n * PITCH
    t = cq.Workplane("XY").box(L, TAPE_W, TAPE_T, centered=(False, True, False))
    for k, byte in enumerate(rows):
        for b in range(8):
            if byte >> b & 1:
                t = t.cut(cq.Workplane("XY").center(k * PITCH + PITCH / 2, TRACKS[b]).circle(DATA_D / 2).extrude(TAPE_T))
        t = t.cut(cq.Workplane("XY").center(k * PITCH + PITCH / 2 + FEED_DX, FEED_Y).circle(FEED_D / 2).extrude(TAPE_T))
    return t
def contact_bar(x=0.0):
    """brass common bar under the tape, 3 mm round, across the tracks"""
    return cq.Workplane("XZ").workplane(offset=-14).center(x, -1.5).circle(1.5).extrude(28)
def finger(y, x0):
    """leaf spring 1.0 wide x 0.15 thick x 22 long with a 0.5 mm radius tip; tip rests on the tape at x0"""
    leaf = cq.Workplane("XY").box(22, 1.0, 0.15, centered=(False, True, False)).translate((x0, y, TAPE_T + 0.5))
    tip = cq.Workplane("XY").sphere(0.5).translate((x0, y, TAPE_T + 0.5))
    return leaf.union(tip)
def finger_comb():
    parts = [finger(y, 0.0).val() for y in TRACKS] + [finger(FEED_Y, -FEED_DX).val()]
    return cq.Workplane("XY").add(cq.Compound.makeCompound(parts))
def feed_drum(x=14.0):
    """pin drum under the tape downstream of the read station (axis along Y); pins stand 0.8 above the rim at the centre line"""
    zc = -DRUM_D / 2 + 0.0
    d = cq.Workplane("XZ").workplane(offset=-4).center(x, zc).circle(DRUM_D / 2).extrude(8)
    for k in range(DRUM_PINS):
        a = 2 * math.pi * k / DRUM_PINS
        px, pz = x + (DRUM_D / 2) * math.sin(a), zc + (DRUM_D / 2) * math.cos(a)
        pin = cq.Workplane("XY").circle(PIN_D / 2).extrude(0.9).translate((0, 0, 0))
        pin = pin.rotate((0, 0, 0), (0, 1, 0), math.degrees(a)).translate((px, 0, pz))
        d = d.union(pin)
    return d
def punch_block(x=-24.0):
    """steel die plate (below) with 9 holes and punch guide (above) with 9 holes; 9th is the feed-hole punch"""
    die = cq.Workplane("XY").box(16, 28, 4, centered=True).translate((x, 0, -2.0))
    guide = cq.Workplane("XY").box(16, 28, 10, centered=True).translate((x, 0, TAPE_T + 0.2 + 5.0))
    for y in TRACKS:
        die = die.cut(cq.Workplane("XY").center(x, y).circle(1.0).extrude(-4).translate((0, 0, 0)))
        guide = guide.cut(cq.Workplane("XY").center(x, y).circle(0.95).extrude(10).translate((0, 0, TAPE_T + 0.2)))
    die = die.cut(cq.Workplane("XY").center(x - FEED_DX, FEED_Y).circle(0.65).extrude(-4))
    guide = guide.cut(cq.Workplane("XY").center(x - FEED_DX, FEED_Y).circle(0.55).extrude(10).translate((0, 0, TAPE_T + 0.2)))
    return die, guide
def punch_pins(x=-24.0, up=1.5):
    pins = []
    for y in TRACKS:
        pins.append(cq.Workplane("XY").center(x, y).circle(0.9).extrude(14).translate((0, 0, TAPE_T + 0.2 + up)).val())
    pins.append(cq.Workplane("XY").center(x - FEED_DX, FEED_Y).circle(0.5).extrude(16.7).translate((0, 0, TAPE_T + 0.2 + up)).val())
    return cq.Workplane("XY").add(cq.Compound.makeCompound(pins))
def solenoids(x=-24.0):
    """9 coil bodies (dia 14, 22 high) above the guide in two staggered rows each side of the line of pins (levers not modelled)"""
    bodies = []
    for i, y in enumerate(TRACKS + [FEED_Y]):
        side = 1 if i % 2 == 0 else -1
        bodies.append(cq.Workplane("XY").center(x + side * 12, y * 1.25).circle(7).extrude(22).translate((0, 0, 20)).val())
    return cq.Workplane("XY").add(cq.Compound.makeCompound(bodies))

def ratchet(x=14.0, y0=14.0, rw=12.0, n=10):
    """ratchet wheel (10 teeth, tip radius rw) on the drum shaft outside the tape edge (y0 .. y0+4), pawl on its lever, detent leaf"""
    zc = -DRUM_D / 2
    pts = []
    for k in range(n):                       # sawtooth: radial face then ramp
        a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1) / n
        pts += [(rw * math.cos(a0), rw * math.sin(a0)), (0.72 * rw * math.cos(a0 + 0.02), 0.72 * rw * math.sin(a0 + 0.02))]
    # tooth k: tip at a0, root at a0 + (small); ramp back to the next tip at a1 (the points above are tip, root pairs)
    wheel = cq.Workplane("XZ").workplane(offset=-(y0 + 4)).polyline(pts).close().extrude(4).translate((x, 0, zc))
    shaft = cq.Workplane("XZ").workplane(offset=-(y0 + 4)).center(x, zc).circle(2.0).extrude(y0 + 4 + 4)
    pawl = cq.Workplane("XY").box(16, 2.0, 1.5, centered=(False, True, True)).translate((x + 4, y0 + 2, zc + rw - 0.5))
    detent = cq.Workplane("XY").box(14, 2.0, 0.4, centered=(False, True, True)).translate((x - 18, y0 + 2, zc + rw * 0.72 + 0.4))
    return wheel.union(shaft), pawl, detent
def levers(x=-24.0):
    """nine flat levers (1 : 1) from each pin (x, y) to the axis of its coil (x +- 12, 1.25 y); 2.0 wide, 1.5 thick, at z = 16.5 (the feed-hole lever at 18.5, over the others)"""
    bars = []
    for i, y in enumerate(TRACKS + [FEED_Y]):
        side = 1 if i % 2 == 0 else -1
        xa, ya = (x, y) if i < 8 else (x - FEED_DX, FEED_Y)
        xb, yb = x + side * 12, y * 1.25
        L = math.hypot(xb - xa, yb - ya); ang = math.degrees(math.atan2(yb - ya, xb - xa))
        bar = cq.Workplane("XY").box(L, 2.0, 1.5, centered=(False, True, True)).rotate((0, 0, 0), (0, 0, 1), ang).translate((xa, ya, 16.5 if i < 8 else 18.5))
        bars.append(bar.val())
    return cq.Workplane("XY").add(cq.Compound.makeCompound(bars)), bars
def tape_out_finger():
    return finger(11.4, 0.0)
def reels():
    """supply roll (318 m: 205 mm) is too big for the bench model: drawn as a 236 mm disc 25 mm wide on a 40 mm core at the supply end, take-up as a catch bin box"""
    sup = cq.Workplane("XZ").workplane(offset=-12.7).center(-110, 118).circle(118).circle(20).extrude(25.4)
    return sup
def frame():
    base = cq.Workplane("XY").box(120, 60, 6, centered=True).translate((-4, 0, -22))
    return base
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    t, bar, comb, drum, fr = tape(), contact_bar(), finger_comb(), feed_drum(), frame()
    die, guide = punch_block(); pins = punch_pins(); sol = solenoids()
    rat, pawl, det = ratchet(); lev, lev_list = levers(); toff = tape_out_finger()
    parts = {"tape": t, "contact_bar": bar, "finger_comb": comb, "feed_drum": drum, "die_plate": die, "guide_plate": guide, "punch_pins": pins, "solenoids": sol, "frame": fr, "ratchet_wheel": rat, "pawl": pawl, "detent": det, "levers": lev, "tape_out_finger": toff}
    for name, w in parts.items():
        v = w.val(); print(f"{name}: valid {v.isValid()}, volume {v.Volume():.1f} mm3")
    # checks
    def inter(a, b): return a.val().intersect(b.val()).Volume()
    print("tape x pins at rest:", inter(t.translate((-24 - PITCH / 2, 0, 0)), pins), "mm3 (must be 0: pins retracted 1.5 above)")
    print("tape x contact bar:", inter(t, bar), " fingers x bar:", inter(comb, bar), " guide x pins:", inter(guide, pins))
    # contact logic: tape row 0 (byte 0b10110010) placed with its centre under the data fingers: x_row = PITCH/2 -> shift tape by -PITCH/2
    row0 = t.translate((-PITCH / 2, 0, 0)); bits = []
    for b in range(8):
        tip = cq.Workplane("XY").sphere(0.5).translate((0.0, TRACKS[b], TAPE_T + 0.5 - 0.12))      # finger tip pressed 0.12 down
        bits.append(int(tip.val().intersect(bar.val()).Volume() > 1e-6 and tip.val().intersect(row0.val()).Volume() < 1e-6))
    print("fingers touch the bar through holes of row 0: bits", ''.join(map(str, bits[::-1])), "(expected 10110010)")
    blocked = cq.Workplane("XY").sphere(0.5).translate((0.0, TRACKS[0], TAPE_T + 0.5 - 0.12)).val().intersect(tape(rows=(0,)).translate((-PITCH / 2, 0, 0)).val()).Volume()
    print("finger on an unpunched row presses into the paper (volume %.3f, must be > 0), it cannot reach the bar" % blocked)
    bad = sum(1 for i in range(len(lev_list)) for j in range(i + 1, len(lev_list)) if lev_list[i].intersect(lev_list[j]).Volume() > 1e-6)
    print("lever pairs that touch each other:", bad, "(must be 0)")
    print("levers x coil bodies:", inter(lev, sol), "(must be 0: levers pass under the coils, armature rods not modelled)")
    print("pawl x ratchet wheel (pawl rests on a tooth):", inter(pawl, rat), "mm3; detent x wheel:", inter(det, rat), "mm3; wheel x tape:", inter(rat, t.translate((14, 0, 0))), "(must be 0: wheel is outside the tape edge)")
    print("tape-out finger x bar:", inter(toff, bar), "(tip is 0.5 above the paper, reaches the bar only where there is no paper)")
    asm = cq.Workplane("XY").add(cq.Compound.makeCompound([w.val() for w in parts.values()]))
    cq.exporters.export(asm, f"{out}/tape_machine.step"); cq.exporters.export(asm, f"{out}/tape_machine.stl", tolerance=0.03)
    for name in ("feed_drum", "finger_comb", "punch_pins", "tape"):
        cq.exporters.export(parts[name], f"{out}/{name}.step")
    bb = asm.val().BoundingBox(); print(f"assembly bbox {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm; drum diameter {DRUM_D:.2f}")
