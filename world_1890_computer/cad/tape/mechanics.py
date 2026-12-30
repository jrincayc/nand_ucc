"""Tape machine mechanics (TAPE_MACHINE.md): punch hammer energy and timing, ratchet and pawl, detent, feed accuracy, reel sizes.
Stdlib only.  Every number marked EST is an estimate from handbook-type values, not a measurement: the paper, the punch and the solenoids must be tested.
Run: python3 mechanics.py"""
import math
PITCH = 2.54; T = 0.10                      # mm, row pitch, paper
# ---- punch pin: energy balance (EST: shear stress of paper 30 MPa, safety x3)
hole_d = 1.83; perim = math.pi * hole_d
tau = 30.0                                  # MPa = N/mm2   EST
F_shear = perim * T * tau                   # N, peak
E_shear = 0.5 * F_shear * T * 1e-3          # J, force rises then drops over about one thickness
print(f"shear: perimeter {perim:.2f} mm, peak force {F_shear:.1f} N (EST), energy {E_shear*1e3:.2f} mJ; with x3 on stress: {3*F_shear:.0f} N, {3*E_shear*1e3:.1f} mJ")
# pin + armature moved by a solenoid through a 1:1 lever (the lever only offsets the coil from the pin line)
m = 3e-3                                    # kg armature + lever + pin   EST
F_sol = 20.0                                # N average over 0.8 mm (from the earlier sizing)
F_spring = 2.0                              # N return spring
travel_free = 0.5e-3                        # pin tip 0.3 mm above the paper + 0.2 mm lead into the guide; paper at 0.6 mm
a = (F_sol - F_spring) / m
v = math.sqrt(2 * a * travel_free)
Ek = 0.5 * m * v * v
print(f"hammer: free travel {travel_free*1e3:.1f} mm, a {a:.0f} m/s2, speed {v:.1f} m/s, kinetic energy at the paper {Ek*1e3:.1f} mJ, plus {(F_sol-F_spring)*0.3e-3*1e3:.1f} mJ from the force during the cut")
margin = (Ek + (F_sol - F_spring) * T * 1e-3) / (3 * E_shear)
print(f"energy margin over the x3 shear energy: {margin:.1f}")
# coil: 24 V, 24 ohm (1 A), L about 30 mH  (EST), current rise tau = L/R
L, R = 0.030, 24.0; tau_c = L / R
t_free = math.sqrt(2 * travel_free / a)
print(f"coil time constant {tau_c*1e3:.2f} ms; free flight {t_free*1e3:.2f} ms; force is low in the first ms, so allow about 3 ms to the cut. Strike pulse needed about 5 ms; the protocol uses 30 ms (safe), 8 ms would do")
# ---- ratchet and pawl
pins = 10; step_deg = 360 / pins
rw = 12.0                                   # mm, ratchet wheel tip radius (EST choice)
tooth_pitch = 2 * math.pi * rw / pins
pawl_stroke = tooth_pitch + 1.0             # overtravel 1 mm
drag = 0.5                                  # N paper drag + drum friction (EST)
r_drum = pins * PITCH / math.pi / 2
torque = drag * r_drum * 1e-3 + 0.3e-3      # N m (paper + friction 0.3 mN m EST)
F_pawl = torque / (rw * 1e-3)
sol_stroke = 3.0; ratio = pawl_stroke / sol_stroke
print(f"ratchet: {pins} teeth, {step_deg:.0f} deg per row, wheel radius {rw} mm, tooth pitch {tooth_pitch:.2f} mm, pawl travel {pawl_stroke:.1f} mm; "
      f"with a {sol_stroke} mm solenoid the lever ratio is {ratio:.1f}; tangential force needed {F_pawl*1e3:.0f} mN (paper drag {drag} N at the drum radius {r_drum:.2f} mm) against {20/ratio:.1f} N available")
# detent: a spring ball or leaf in a V on the wheel, holds the position within the tooth flank play
flank_play = 0.15                           # mm at the wheel rim EST
print(f"detent: rim play {flank_play} mm = {flank_play/rw*r_drum:.3f} mm at the drum pin circle; the pins sit in the feed holes (1.17 hole, 1.0 pin: 0.085 mm each side), so the row is located by the pin, not by the ratchet")
print(f"row pitch error: ratchet teeth cut by a dividing head at 10 divisions, pins on the drum circle: error bound about 0.05 mm per row, NOT cumulative because each row is located by its feed hole on a pin")
# ---- feed timing
t_feed = 40e-3
tick = 1.4e-3
print(f"feed pulse {t_feed*1e3:.0f} ms = {t_feed/tick:.0f} ticks; the pawl solenoid needs about 10 ms to stroke 3 mm (a = F/m with 5 g: {math.sqrt(2*3e-3/((20/ratio*ratio)/5e-3))*1e3:.1f} ms), so 40 ms is conservative and 15 ms would do")
# ---- tape reels
for bits in (266e3, 1e6):
    rows = bits / 8; L_m = rows * PITCH * 1e-3
    area = L_m * 1e3 * T                      # mm2 of paper cross-section
    d_core = 40.0
    D = math.sqrt(4 * area / math.pi + d_core ** 2)
    print(f"{bits/1e3:.0f} kbit: {rows:.0f} rows, {L_m:.0f} m of tape, roll diameter {D:.0f} mm on a {d_core:.0f} mm core (no gaps; real rolls are looser, say x1.15: {D*1.15:.0f} mm)")
# ---- tape out finger: tenth finger over the bar at y = 11.4 mm (outside the data holes at 9.8 mm edge)
print("tape-out finger: y = +11.4 mm, 1.0 mm wide; paper present keeps it off the bar (contact open); no paper, it touches the bar (status bit2). Edge of data holes 8.89 + 0.92 = 9.81 mm; tape edge 12.7 mm.")
