# The model simulated by `sim/`

Units: A, V, ohm, ampere-turn (At), us, uWb, uH. (1 uWb/us = 1 V.)
This describes `sim/src/main.rs` as it is, including its shortcuts.

## Circuit

One transmitting core A, `n` = 2 identical receiving cores B, one diode.

      driver I0(t) --N0--> [core A] --N1-- diode -- R -- L --+-- N2 [core B]
                                                             |   (n in series)
                                    loop current i(t) >= 0   +-- N2 [core B]

Design simulated: N0 = 29, N1 = 31, N2 = 4 (book, Table 9.2).

## Variables
* i: loop current. Phi_A, Phi_B: switching flux of one core.
* F_A = N0*I0 - N1*i: net mmf on A (node equation).
* F_B = N2*i: mmf on each B.
* I0(t) = Ip * min(t/t_r, 1): driver, an ideal current source with linear rise.

## Core switching (ONE)
A square-loop core switches at a rate proportional to the mmf above threshold
(eq. 9.3 applied instantaneously):

    dPhi/dt = Phi_s * (F - F0) / Gs     if F > F0 and flux remains, else 0

Phi_s: total switching flux; F0: threshold; Gs: switching constant.
No switching waveform shape, temperature or history.

## Loop equation

    N1 dPhi_A/dt = n N2 dPhi_B/dt + Vd(i) + R i + L di/dt

Each time step (0.02 us) is solved for i by bisection. di/dt is a backward
difference; the fluxes then advance by an explicit step. A stops when its flux is
used up; B stops when full. The pulse ends at 20 us.

## Diode
Vd(i) = k * V(i), interpolated in log(i) between these points read approximately
from fig. A.9 (germanium), with V = 0.31*(i/0.001)^0.3 below 1 mA:

| i (A) | .001 | .010 | .037 | .083 | .165 | .5 | 1.0 |
|---|---|---|---|---|---|---|---|
| V | .31 | .45 | .58 | .75 | .92 | 1.30 | 1.6 |

No reverse current, capacitance or recovery time.

## Parameters and spreads (book)

| | middle | spread |
|---|---|---|
| Phi_s | 0.320 uWb | +-7.8% |
| F0 | 0.210 At | +-4.8% |
| Gs | 0.5075 At us | +-7.4% |
| Ip | 0.1125 A | +-11.1% |
| diode scale k | 1.0 | +-15% |
| R (whole loop) | 1.75 ohm | +-43% |

## Worst case for passing a ONE
A: low Phi_s, low Ip; high F0, Gs, k, R. B: high Phi_s; high F0, Gs. t_r = 2 us.
"Works" means B ends at least 99% switched. The "largest spread" figures are
found by bisection, widening one spread (or all, by a common factor) until it fails.

## ZERO read
A core holding ZERO is already saturated in the read direction. Its remaining
flux is treated as a linear, reversible inductance (after fig. 9.5):

    Phi_A(F_A) = dPhi * clamp(F_A / F_S, 0, 1)
    dPhi = Phi_s (1-S)/(1+S),   F_S = 5 F0 = 1.05 At

S is the squareness. The loop equation is as above with this Phi_A. B switches by
the square-loop law but with the lower noise threshold F0p = 0.15 At, and i is
clamped at zero (the diode).

Values used (worst case for noise): Phi_s, Ip high; Gs, R, k low; t_r = 1 us.
Simulated for 4 us; the fall of the drive pulse is not simulated, on the
assumption that the diode blocks the reversed voltage.
The result is the fraction of B switched by one read. B is assumed to keep all
of it, so repeated reads add up.

## Restoring limit
B holds a fraction x of a ONE and is read into the next cores. The limit is the
largest x for which less than x is written onward, so that weak signals die out.
Computed with spreads favouring noise and L = 0.

## Validation
Only against the book's own design numbers: switching time 6.44 us (book 6) slow,
5.56 us (book 5.54) at high drive; current 0.098 A (book 0.107). Nothing has been
compared with a measured circuit. The ZERO model has no independent check.

## Not modelled
Inverse noise (B driving current back toward A), back-loop loading, winding
leakage and stray capacitance, diode reverse behaviour, temperature, eddy
currents, driver impedance, chains longer than one step, clock phases.

## Copper oxide disc (`sim/src/cuox.rs`)
The germanium diode is replaced by a junction with a capacitor across it, for a
disc of area a (cm2):

    x > 0:  v = k*( vk*(1 - exp(-x/(0.005 a))) + x*rs/a )
    x <= 0: v = x*rrev/a
    i = x + c*a*dv/dt

x: junction current, v: diode voltage, i: loop current (may now be negative).
vk, rs: fit to two static points; rrev: reverse resistance; c: capacitance, held
constant against voltage. Loop equation as before with v in place of Vd.
The 0.005 a knee rounding is an assumption.

**Inverse noise** (added here): one B is read and N2 drives the loop FORWARD
through the diode with a half-sine of 2.5 us carrying B's whole flux. A is written by -N1*i above
F0p. 2.5 us is about the book's unloaded switching time; loaded cores are slower
and would give less noise.

**Pass test**, L = 10 uH, S = 0.9: ONE written >= 0.99 with N0 <= 45 and drop +15%;
ZERO noise < 0.001 per read with drop -15%; inverse noise < 0.05.

## Network and chain (`sim/src/net.rs`, `sim/src/chain.rs`)
Any number of cores and diode loops. One sign convention, positive mmf toward ONE:

    F_c = sum_m n_mc i_m - D_c(t)                 (D_c: driver ampere-turns)
    0   = -sum_c n_mc dPhi_c/dt - v_m - R i_m - L di_m/dt

Phi_c = phi_c + psi_c. phi follows the square-loop law in both directions
(|F| > F0), clamped to 0..Phi_s. psi = Phi_s (1-S)/(1+S) * clamp(F/(5 F0), -1, 1)
is reversible. Loops are solved together by repeated one-loop bisection
(up to 40 sweeps, 0.05 us steps).

Chain: loop c has N1 on core c and N2 on core c+1; even and odd cores are driven
on alternate 14 us phases (pulse 12 us, rise 2 us slow or 1 us fast, fall 1 us).
Slow corner: high F0 and Gs, low drive, high diode drop and R. Fast corner: the
reverse, with F0 = the noise threshold 0.15 At. All cores are identical, at
middle flux. This checks the circuit, but has not been compared with hardware.
