#!/usr/bin/env python3
"""Toothed electromagnetic dog clutch in the 60 x 20 envelope: continuous coil against pulsed, dog stress. All inputs hand estimates."""
import math
rho, mu0 = 0.0175, 4e-7*math.pi          # ohm mm2/m, H/m
OD, ID, L = 60.0, 40.0, 20.0             # envelope; coil bore (shaft sleeve + armature)
gap, B = 2.0e-3, 0.6                     # dog engagement travel, flux density in the gap
Apole = math.pi/4*(0.056**2-0.044**2)    # armature face area, m2
F = B**2*Apole/(2*mu0)
NI = B*gap/mu0
sec = (OD-ID)/2*(L-6)                    # coil section mm2 (6 mm of the length is armature and wall)
Acu = 0.45*sec
MLT = math.pi*(OD+ID)/2/1000
print(f"pull at {gap*1e3:.0f} mm gap, {B} T: {F:.0f} N ; ampere-turns {NI:.0f}")
print(f"coil section {sec:.0f} mm2, copper {Acu:.0f} mm2, mean turn {MLT*1000:.0f} mm")
for V in (24,):
    aw = NI*rho*MLT/V                    # wire area from NI = V aw / (rho MLT)
    d = math.sqrt(4*aw/math.pi); N = Acu/aw; I = NI/N; P = V*I
    print(f"{V} V: wire d{d:.2f}, {N:.0f} turns, {I:.2f} A, {P:.0f} W")
    area = math.pi*OD/1000*L/1000*2*0.7+2*math.pi/4*(OD/1000)**2*0.5
    print(f"  continuous: case area about {area*1e4:.0f} cm2, rise at 10 W/m2K: {P/(10*area):.0f} K (limit about 90 K)")
    print(f"  allowed continuous power at 60 K: {10*area*60:.1f} W")
    print(f"  pulsed 0.2 s, one shift every 10 s: mean {P*0.02:.2f} W")
T = 35.0; n = 12; rm = 0.021; hh, w = 4.0, 5.0
f = T/(rm*n)
print(f"dogs: {n} at r {rm*1e3:.0f} mm, {f:.0f} N each, flank pressure {f/(hh*w):.1f} MPa, root shear {f/(w*6):.1f} MPa")

# Pulsed two-winding version: how big must it be? NI for the dog travel (gap), coil limited to I amps at 24 V.
print("\npulsed, two windings, 24 V: coil outside the dog circle")
for OD, gap, I in ((60, 4e-3, 5), (60, 4e-3, 38), (90, 4e-3, 5), (100, 4e-3, 5), (100, 3e-3, 5)):
    ni = 0.6*gap/mu0
    mlt = math.pi*(OD-8)/1000                  # mean turn of a coil about 8 mm radial depth at the rim
    aw = ni*rho*mlt/24                          # wire area for NI = V aw / (rho MLT)
    N = ni/I; Acu = N*aw; sec = Acu/0.45
    print(f"OD {OD}, travel {gap*1e3:.0f} mm, pulse {I} A: NI {ni:.0f}, N {N:.0f}, wire d{math.sqrt(4*aw/math.pi):.2f}, coil section {sec:.0f} mm2 each, two coils {2*sec:.0f} mm2")
