# Notes from Meyerhoff (ed.), *Digital Applications of Magnetic Devices*, 1960

Read from page images of the scanned PDF (out of copyright). Equations and tables
are copied from the page images; surrounding text is paraphrased. The OCR text
layer is not reliable for equations.

## Core data (App. A.1, Burroughs 231-001 ceramic / 231-002 stainless bobbin)

| quantity | value |
|---|---|
| saturation flux Phi_s | 0.295 min, 0.345 max uWb |
| threshold F0 | 0.200 to 0.220 A-t |
| switching constant Gs | 0.470 to 0.545 A-t us |
| noise threshold F0p | 0.15 A-t min |
| d-c threshold | about 0.12 A-t min |
| squareness S | at least 0.90 |

Switching: Fs = Gs/(Ts - 0.5 Tr) + F0, with Tr <= 0.8 Ts.
Temperature, per deg C: Phi_s -2.18e-4 uWb above 0 C (-6.7e-5 below);
Gs -3.5e-4 A-t us; F0 -3.0e-4 A-t.

## Diodes (App. A.2)
* Part II (current-driven) loops depend mostly on the forward characteristic.
  Inverse impedance above a few kohm and a rating of a few tens of volts suffice.
* Part III/IV (series) amplifiers depend much more on the inverse characteristic.
* Germanium minimum forward curve (fig. A.9, approximate): 0.3 V at 1 mA,
  0.4 V at 10 mA, 0.6 V at 100 mA, 1.0 V near 400 mA.

## Ch. 9, single-diode (SD) loop
Fundamentals: v = N dphi/dt; loop sum N*I = 0 across coupled windings; T_A >= T_B
for complete transfer.

    (9.7)  N1 = N2*PhiBmax/PhiAmin + SumV_Lmax*T_BLmax/PhiAmin
    (9.8)  SumV_Lmax = V_DLmax + I_L*R_Cmax
    (9.9)  N0 = N1*I_L/I_0L + F_ALmax/I_0L
    (9.10) T_ALmax = (N1*PhiAmax - N2*PhiBmin)/SumV_Lmin
    (9.11) T_p = (N2*PhiB - p_n*N1*PhiAmin)/SumV_pmin
    (9.12) T_AHmin = (N1*PhiAmin - N2*PhiBmax)/SumV_Hmax
    (9.13) I_H = (N0*I_0H - F_AHmin)/N1
    (9.14) V_0HPmax = (N0/N1)*(1.65*N2*PhiBmax/T_BHmin + SumV_Hmax)

Example: p_n 0.1 (both B cores read together), I_0L 0.100 A (rise 2 us, duration
20 us), I_0H 0.125 A (rise 1 us), R_C 1.0 to 2.5 ohm, diode 1N279, T_BL 6.0 us.

Table 9.2:

| N2 | N1 | N0 | T_AHmin us | I_H A | T_BHmin us | V_0HP V |
|---|---|---|---|---|---|---|
| 2 | 34 | 60 | 5.24 | .212 | 2.65 | 3.28 |
| 3 | 31 | 38 | 5.30 | .144 | 2.63 | 2.56 |
| 4 | 31 | 29 | 5.54 | .107 | 2.57 | 2.25 |
| 5 | 31 | 24 | 5.56 | .087 | 2.52 | 2.14 |
| 6 | 32 | 21 | 5.50 | .073 | 2.49 | 2.06 |
| 7 | 33 | 19 | 5.45 | .063 | 2.48 | 2.01 |
| 8 | 35 | 18 | 5.62 | .059 | 2.65 | 1.88 |
| 9 | 36 | 17 | 5.47 | .051 | 2.63 | 1.91 |

N2 = 4 is chosen for an iterative chain; N2 = 8 if the B cores are read separately.

### ZERO noise (sec. 9.6, 9.9)
Non-squareness gives a short, low current pulse on every ZERO transfer, which can
accumulate in B over many reads. It is suppressed by leakage inductance, or an
added inductance. Split-winding (SW) loops are more susceptible and get a choke:

    (9.26) L = n(1-S)*N1^2*PhiA / (F_S + 2*(N1/N2)*F0p),  F_S about 5*F0

SW example: N2 = 8, R = 10 ohm +-5%, L = 12 uH +-15%, giving N1 = 40,
T_ALmax 13.6 us, T_AHmin 4.38 us, T_BHmin 2.52 us, V_0HP 3.56 V.

## Ch. 16-17, series magnetic amplifiers (voltage-driven)
* Load and output winding in series with a low-impedance clock source. The
  complementing amplifier inverts with a half-cycle delay; the asserting one
  reverses input and bias polarity. Logic is single-level diode gating.
* A sine-wave clock is practical: easier to generate and distribute, less
  inductive and capacitive loss, lower diode recovery current.
* Ch. 17 example: 707 kc; output 120 mA, 20 V max per gold-bonded Ge diode; an
  input takes 1/5 of maximum output.
* Table 17.1, gain of the ideal circuit 4000, falling as losses are added:
  space factor 160; power pulse +10% and core +-5%, 84; voltage and resistors
  +-10%, 50; diode and copper losses, 40; with capacitance and recovery, about 5-7.
* Core condition (17.14): E+max*Tmax/N1 <= Phi_s,min.
