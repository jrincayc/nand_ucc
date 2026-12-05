"""Numbers behind DRIVES.md. Inputs marked ASSUMED are not measured or designed."""
from math import pi
from itertools import product

SCREW = 4.0                       # lead screw pitch
print("Threads on the cell's own parts (pitch: lead screw turns per spindle turn)")
for p, use in ((1.5, "M33, M39 spindle threads"), (2.0, "M16"), (3.0, "Tr12x3"),
               (4.0, "Tr20x4"), (2*pi, "module 2 chuck worm")):
    print(f"  {p:6.4f}  {p/SCREW:6.4f}  {use}")
print(f"  11:7 gives {SCREW*11/7:.4f}: error {(SCREW*11/7/(2*pi)-1)*100:+.3f} %, "
      f"{30*(SCREW*11/7/(2*pi)-1):+.3f} mm over the 30 mm worm")

print("\nSpindle rpm for diameters 8 to 95 (ASSUMED cutting speeds, m/min)")
for name, v in (("carbon tool steel", 10), ("high speed steel", 25), ("threading", 4)):
    print(f"  {name} {v}: {1000*v/(pi*95):.0f} to {1000*v/(pi*8):.0f}")

KC = 2500                         # ASSUMED specific cutting force, mild steel, N/mm2
print("\nTurning (force N, power W at 25 m/min, torque N m at d95)")
for a, f in ((0.5, 0.1), (1, 0.15), (2, 0.2)):
    F = KC*a*f
    print(f"  depth {a}, feed {f}: {F:.0f}, {F*25/60:.0f}, {F*0.0475:.0f}")
print("\nFlat belt on the 100 mm spindle pulley, 70 wide (ASSUMED 6 to 10 N per mm width)")
for w in (6, 10):
    print(f"  {w}: pull {w*70} N, torque {w*70*0.05:.0f} N m")
drill = KC*0.1*(26**2-12**2)/8/1000
print(f"\nDrill 26 after 12 pilot, feed 0.1: torque about {drill:.0f} N m")
grip = 2*5000*0.15*2*0.008        # ASSUMED 5 kN per M8 screw, friction 0.15
print(f"Two M8 screws on a 16 shank hold about {grip:.0f} N m")

RATE = 50                         # ASSUMED ratchet stepper limit, steps/s
STEP = 0.01
print(f"\nStepper feed, {STEP} mm per step at {RATE} steps/s: {RATE*STEP} mm/s")
print(f"  saddle travel 158..620: {(620-158)/(RATE*STEP)/60:.0f} min")
print(f"  highest rpm at feed 0.1 mm/rev: {RATE*STEP/0.1*60:.0f}")
print(f"  26 mm centre point, one pass: {26/(RATE*STEP):.0f} s")
for rpm in (50,):
    print(f"  steps/s to follow a 4 mm thread at {rpm} rpm by stepper: {4*rpm/60/STEP:.0f}")
print(f"  lead screw from motor at 200 rpm: {200*SCREW/60:.0f} mm/s, travel in {(620-158)/(200*SCREW/60):.0f} s")
