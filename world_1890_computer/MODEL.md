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
Winding leakage and stray capacitance, temperature, eddy currents, flux decay
in a core left idle (a stopped clock is only tested at phase boundaries),
rectifier forward drop and recovery in the clock strings, winding resistance of
the driven strings, coupling between strings, two clock phases made from one
sine source. The sections below add what was built after the first version
(inverse noise, back-loop loading, chains, clock phases and driver impedance are
now modelled; see them for what exactly).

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

## Gates, fan-out and circuits (`sim/src/gate.rs`)
A circuit is a list of cores, each with a depth (0, 1, 2, ...), and a list of loops.
Each loop has one diode, a resistance R (same spread as above), an inductance L
(60 uH default, spread 15%) and a set of windings `(core, turns)`. Turns are
signed: a negative turn count is a winding wound the other way, so the loop
current pushes that core toward ZERO.

* **Pass / OR**: several loops wound on one receiving core with the same sense.
  Any input ONE writes it.
* **Inhibit** (A and not B): B's loop is wound reversed (Ni turns) on the gate
  core. B ONE cancels A's write by the reversed mmf; the gate stays ZERO.
* **NOT** = inhibit(ONE, x). **AND** = inhibit(x, inhibit(x, y)). **NAND** = OR(NOT a, NOT b).
  ONE constants are cores kept at flux Phi_s by the circuit (`set`), driven with the
  opposite sign so they refill every cycle.
* **Fan-out**: a loop carries one output winding on the sender and one input
  winding per receiver. Measured limit: <= 2 receivers per loop. Three, or two
  where one is an OR gate, fails in the fast corner (noise accumulated in the
  receiver that should stay ZERO). Circuits with more users insert buffer
  cores (one receiver each).
* **Clock**: a core of depth d is driven in phase d mod 2. Inputs are written at
  the start of the phase whose parity equals the input core's depth parity, so
  a word is injected as cores of both parities see their inputs in the right
  phase. A circuit therefore needs 2 phases per depth step of its longest path
  and every path to a gate must have equal depth (delay cores balance them).
* **Idle**: bits 3 and 4 of a test word stop the clock (zero drive on all cores)
  for 20 phase lengths before an even or odd phase, to check that a flux pattern
  survives. There is no decay in the model, so this only tests that the stored
  state is a state of the circuit, not that a real core keeps its flux.
* **Test method**: a fixed word list (24 words for the adder) is run through
  the circuit and `run()` returns the smallest ONE and the largest ZERO flux
  (fractions of Phi_s) over all outputs. Margin = smallest ONE - largest ZERO.
  Builds are random at book spreads (flux, F0, Gs, drive, diode drop, R, L, squareness)
  and at 1.5x spreads; yield = fraction of builds with margin >= 0.5.

## Drive waveform and source impedance (`gate.rs`, `clock_shape`, `clock_drive`)
Default drive: trapezoid, 2 us rise, flat, 2 us fall, over one phase (14 us).
`SINE`: half-sine over the phase instead. Peak ampere-turns are N0 x 0.1125 A.

Finite source impedance: the string of cores sharing a clock winding is driven
by a half-sine voltage source behind an inductance Ls through an ideal rectifier
(current cannot go negative):

    Ls di/dt = vs(t) - e_back,   vs = w Ls I0 cos(w t),   w = pi / phase
    e_back = -29 sum_k dPhi_k/dt  over the driven cores, times `m` (identical strings)

where I0 is the intended peak current. The reflected emf is that of the 29-turn
windings only; winding resistance, rectifier drop and recovery, and string
coupling are not in it. Results are in CLOCK.md.

## Registers and memory harness (`memory_cell`, `register_bit`)
The memory ring and the register bit are `Circuit`s with `set`, `inputs`, `bit_of`
(which word bit feeds each input core) and `expect` (expected value per output).
Their margins and yields are in MEMORY.md and REGISTER.md.

## Core counts (`sim/src/netcount.rs`)
Not a physical model: a mapper from a NAND netlist to inhibit/OR cores with
delay balancing, fan-out buffers and ONE constants. See COUNT.md.

## Core plane data (`sim/src/plane.rs`)
Not simulated. Output voltages of a coincident-current plane come from the
book's equation 23.3 and Goodman's table for the S-1 ferrite core, because the
core model in `net.rs` has the same half-select noise for ONE and ZERO cores
(its reversible flux does not depend on stored state), so it cannot predict the
noise that limits the plane size. See MEMORY_PLANE.md.

## Sense chain and core-material studies
`sim/src/sense.rs` adds a loop with no diode (`Diode::Short`) and an injected emf per
loop (`Net.emf`); see SENSE.md. `gate.rs` has a `GS_SCALE` multiplier on the
switching constant Gs of every core, used with `PHASE_BITS` for the slower-material
runs and a squareness sweep (`coresquare`, `corematerial`, `corematerial2`,
`corematerial3`); see CORES.md. Small cores are scaled geometrically: flux ~ s^2,
threshold and Gs ~ s (same material, smaller path and section).

## Word-organised memory (`sim/src/lsm.rs`)
One read-then-write cycle of one word: select core S, 8 memory cores, per bit a sense loop that also
contains two cores of multiplicity 127.5 (the other 255 words of the plane, stored ONE and ZERO),
information current as a prescribed ampere-turn drive on memory and unselected cores. `Net.mult`
multiplies a core's emf contribution. Diode-free loops (`Diode::Short`). See RAM_LSM.md.
Test: `sdloop chain lsm [name=value ...] [scan|grid|chain|cuchain|words|trace]`.
