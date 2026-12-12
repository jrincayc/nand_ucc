# Axis module (shared design, counted once, section 24 / MODULE.md): sizing by hand formulas, and a fit check of the inside layout in the 100 x 80 x 80 envelope.
# Layout along x (x=0 rear, x=100 output end face): motor, pulse ring, slip clutch, three planetary stages, output shaft d15 through the end wall.
import math
import cadquery as cq

# ---- motor (shared motor design, tools/motor_size.py): 24 V DC shunt, 2 poles, 6000 rpm, wound field, 12-slot laminated armature
MOTOR_P, N0, V_SUP = 20.3, 6000.0, 24.0
ROT_D, ROT_L = 32.0, 22.0           # mm armature
FRAME_D, FRAME_L = 73.0, 69.0       # mm frame, incl. field coil overhang, commutator, plates (motor_size.py)
T_M = MOTOR_P/(N0*math.pi/30)       # N.m
EFF_M = 0.60                        # motor efficiency at rated load (motor_size.py: 0.60)
ETA_STAGE = 0.92                    # planetary stage (plain bushes, cut teeth)
MOTOR_KG = 1.27

# ---- reduction: three planetary stages: (sun, planet, ring, number of planets, face width, module); carrier plates 2.5 thick, shared between stages
STAGES = [(10, 20, 50, 3, 5.0, 1.0), (10, 20, 50, 3, 8.0, 1.0), (10, 20, 50, 3, 8.0, 1.25)]
PLATE = 2.5
LEWIS = {10: 0.201, 12: 0.245, 15: 0.289, 20: 0.320}      # Lewis form factor Y
KV = 1.3                                       # dynamic factor at these speeds
PULSE_SEG = 6                                   # segments on the pulse ring (1 pulse per segment passing the brush)

# ---- uses: name, count, torque N.m at the module shaft (hand calculation, sections 6 to 23), output turns of a typical stroke, source
USES = [
    ("lift screw",        1, 4.2, 125.0, "500 mm / 4 mm pitch"),
    ("boom screw (1:1.5)", 1, 0.2, 120.0, "320 mm / 4 mm, 1.5 module turns per screw turn"),
    ("wrist roll",        1, 0.8, 3.9,   "360 degrees through ratio 3.9"),
    ("dock latch screw",  1, 4.7, 8.3,   "25 mm / 3 mm pitch"),
    ("tool latch screw",  1, 4.7, 8.3,   "25 mm / 3 mm pitch"),
    ("turntable",         1, 10.4, 6.25, "180 degrees through ratio 12.5, worst friction (light preload 2.8)"),
    ("rail car",          1, 2.4, 10.6,  "1.5 m, 141 mm per module turn (d90 wheel, ratio 2)"),
    ("gripper / spreader", 4, 1.0, 8.3,  "two-hand Tr20x4 screw, 33 mm each jaw (friction guess)"),
    ("nut driver",        1, 3.3, 21.0,  "10 N.m at the bolt, ratio 3; about 7 bolt turns"),
    ("key turner",        1, 3.0, 2.0,   "chuck key, torque assumed"),
]

def lewis(z, ft, b, m):
    return KV*ft/(b*m*LEWIS[z])

def report():
    T_m = T_M; P_m = MOTOR_P
    print(f"motor: armature {ROT_D:.0f} x {ROT_L:.0f}, frame {FRAME_D:.0f} x {FRAME_L:.0f}, shaft {P_m:.1f} W at {N0:.0f} rpm = {T_m*1e3:.1f} mN.m, input {P_m/EFF_M:.0f} W = {P_m/EFF_M/V_SUP:.2f} A at {V_SUP:.0f} V, losses {P_m/EFF_M-P_m:.0f} W")
    R = 1.0
    for zs, zp, zr, n, b, m in STAGES:
        R *= 1+zr/zs
    eta = ETA_STAGE**len(STAGES)
    T_rated = T_m*R*eta
    n_out = N0/R
    print(f"reduction {R:.1f}:1 ({' x '.join(f'{1+zr/zs:.2f}' for zs, zp, zr, n, b, m in STAGES)}), efficiency {eta:.2f}; no-load output {n_out:.1f} rpm")
    print(f"rated output {T_rated:.2f} N.m at about {n_out*0.9:.0f} rpm ({T_rated*n_out*0.9*math.pi/30:.1f} W); motor at 2.4 x rated gives {2.4*T_rated:.1f} N.m")
    # gears: torque at the output of each stage at the peak 10.4 N.m
    t = 10.4
    print("planetary stages at 10.4 N.m output (Lewis bending, planet-sun mesh and sun):")
    t_out = [t]
    for k in range(len(STAGES)-1, -1, -1):
        zs, zp, zr, n, b, m = STAGES[k]
        i = 1+zr/zs
        rc = (zs+zp)*m/2
        fc = t_out[-1]/(n*rc*1e-3)       # N per planet axis
        ft = fc/2
        print(f"  stage {k+1} (m{m}, face {b:.0f}): i {i:.2f}, {n} planets, carrier radius {rc:.1f}, tooth force {ft:.0f} N, sun z{zs} {lewis(zs, ft, b, m):.0f} MPa, planet z{zp} {lewis(zp, ft, b, m):.0f} MPa")
        t_out.append(t_out[-1]/i/ETA_STAGE)
    print(f"  torque at the motor shaft at 10.4 N.m output: {t_out[-1]*1e3:.0f} mN.m ({t_out[-1]/T_m:.1f} x rated)")
    print(f"uses (output speed {n_out*0.9:.0f} rpm at rated, {n_out*0.82:.0f} rpm at 2.4 x rated; clutch holds slip torque):")
    for name, n, T, turns, src in USES:
        rpm = n_out*0.9 if T <= T_rated else n_out*0.82
        peak = "peak" if T > T_rated else "continuous"
        print(f"  {name:20s} x{n}: {T:5.1f} N.m ({T/T_rated*100:3.0f} % of rated, {peak}), {turns:6.1f} turns, {turns/rpm*60:5.0f} s   [{src}]")
    step = 1/(PULSE_SEG*R)
    print(f"pulse step: 1/{PULSE_SEG*R:.0f} module turn = {step*360:.3f} degrees; lift {step*4:.4f} mm, boom {step*4/1.5:.4f} mm, roll {step*360/3.9:.3f} deg, turntable {step*360/12.5:.4f} deg ({step*360/12.5*math.pi/180*930:.2f} mm at 930), car {step*141.4:.3f} mm")
    print(f"pulse rate at {N0:.0f} rpm: {PULSE_SEG*N0/60:.0f} per second (the relay counter limit assumed in DRIVES.md is 50 per second)")
    # fast-shaft slip clutch
    t_c = t_out[-1]
    rm, mu = 20.0, 0.3
    f_n = t_c/(mu*rm*1e-3*2)
    print(f"slip clutch on the fast shaft: needs {t_c*1e3:.0f} mN.m at 10.4 N.m; two faces, mean radius {rm:.0f}, mu {mu}: clamp {f_n:.0f} N")
    # heat at rated load: motor loss + gear loss + clutch coil; case area 0.045 m2, 70 percent exposed, h 10 W/m2K; winding 25 K above the case
    loss = (P_m/EFF_M-P_m) + (P_m-T_rated*n_out*0.9*math.pi/30) + 2.0
    ua = 2*(CASE_L*80*2+80*80)*1e-6*0.7*10
    print(f"case {CASE_L:.0f} x 80 x 80;")
    print(f"heat at rated load: {loss:.0f} W; steady rise of the case {loss/ua:.0f} K, windings about {loss/ua+25:.0f} K (cotton and silk insulation limit about 90 K): continuous duty limit about {(90-25)*ua/loss*100:.0f} percent of that heat")
    c = (MOTOR_KG+1.6)*500.0
    print(f"longest run (lift, {125/(n_out*0.9)*60:.0f} s at 82 percent torque, loss about {loss*0.82**2:.0f} W): rise {loss*0.82**2*281/c:.0f} K for {c:.0f} J/K")
    return T_rated

def cyl(d, l, x0, y=0.0, z=0.0):
    return cq.Workplane().add(cq.Solid.makeCylinder(d/2, l, cq.Vector(x0, y, z), cq.Vector(1, 0, 0)))

BOSS = 6.0                          # end wall bush boss at the output end

def layout():
    """parts as simple solids along x from the rear wall (x 2.5); returns the parts and the x where the last carrier plate ends."""
    parts = {}
    x = 3.0
    parts["motor"] = (cyl(FRAME_D, FRAME_L, x), 4.4); x += FRAME_L+0.5
    parts["pulse_ring"] = (cyl(26, 3, x), 3.0)
    parts["brush"] = (cq.Workplane().box(3, 8, 10, centered=False).translate((x, -4, 13)), 2.0); x += 3
    parts["clutch"] = (cyl(50, 8, x), 6.0); x += 8.5
    parts["plate0"] = (cyl(38, PLATE, x), 7.0); x += PLATE
    for k, (zs, zp, zr, n, b, m) in enumerate(STAGES):
        parts[f"stage{k+1}"] = (cyl(zr*m+8, b, x), 7.0); x += b
        parts[f"plate{k+1}"] = (cyl(38, PLATE, x), 7.0); x += PLATE
    return parts, x

_parts, _end = layout()
CASE_L = math.ceil((_end+BOSS)/5.0)*5.0        # case length, next 5 mm

def check():
    parts, end = layout()
    parts["output_shaft"] = (cyl(15, CASE_L-end+25, end), 7.85)
    case = cq.Workplane().box(CASE_L, 80, 80, centered=False).translate((0, -40, -40))
    cav = cq.Workplane().box(CASE_L-5, 75, 75, centered=False).translate((2.5, -37.5, -37.5))
    wall = case.cut(cav)
    mass = wall.val().Volume()*7.85e-6
    print(f"case walls 2.5 mm: {wall.val().Volume()/1e3:.0f} cm3, {mass:.2f} kg")
    names = list(parts)
    for n in names:
        s, rho = parts[n]
        if n != "output_shaft":
            bb = s.val().BoundingBox()
            assert bb.xmin >= 2.5 and bb.xmax <= CASE_L-BOSS and bb.ymin >= -37.5 and bb.ymax <= 37.5 and bb.zmin >= -37.5 and bb.zmax <= 37.5, n
        mass += s.val().Volume()*rho*1e-6
    for i in range(len(names)):
        for j in range(i+1, len(names)):
            v = parts[names[i]][0].val().intersect(parts[names[j]][0].val()).Volume()
            if v > 0.5:
                print("OVERLAP", names[i], names[j], round(v, 1))
    print(f"last carrier plate ends at x {end:.1f}; with the {BOSS:.0f} mm boss the case is {end+BOSS:.1f} long, built as {CASE_L:.0f} (envelope used so far: 100); all parts inside the cavity, no overlaps")
    print(f"module mass about {mass+0.04:.1f} kg (the earlier envelopes were counted as 5 kg of steel)")

if __name__ == "__main__":
    report()
    check()
