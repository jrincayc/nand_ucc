//! ONE-transfer tolerance study of the single-diode magnetic pulse-amplifier loop,
//! Meyerhoff (ed.), Digital Applications of Magnetic Devices, 1960, ch. 9.
//! Units: A, V, ohm, ampere-turn, microsecond, microweber.
//!
//! Core: dphi/dt = phi_s * (F - F0) / Gs until the flux is used up (eq. 9.3).
//! Loop: N1*vA = nB*N2*vB + Vd(I) + I*R;  node: N0*I0 = N1*I + F_A.
//!
//! NOT modelled: ZERO noise (so this says nothing about telling ZERO from ONE),
//! inverse noise, diode leakage and capacitance, inductance.

#[derive(Clone, Copy)]
struct Params {
    flux: f64,         // saturation flux of one core
    threshold: f64,    // F0
    switch_const: f64, // Gs
    drive: f64,        // read current peak
    diode: f64,        // multiplier on the mean diode curve
    resistance: f64,   // loop copper
}

const NPAR: usize = 6;
const NAMES: [&str; NPAR] = ["flux", "threshold", "switch const", "drive", "diode drop", "resistance"];
/// Middle value and half-width (fraction): core table A.1, drive sec. 9.7, diode fig. A.9.
const MID: [f64; NPAR] = [0.320, 0.210, 0.5075, 0.1125, 1.0, 1.75];
const BOOK: [f64; NPAR] = [0.078, 0.048, 0.074, 0.111, 0.15, 0.43];

impl Params {
    fn from(v: [f64; NPAR]) -> Self {
        Params { flux: v[0], threshold: v[1], switch_const: v[2], drive: v[3], diode: v[4], resistance: v[5] }
    }
}

/// Mean germanium diode drop, read approximately from fig. A.9.
fn diode_volts(i: f64) -> f64 {
    const I: [f64; 7] = [0.001, 0.010, 0.037, 0.083, 0.165, 0.500, 1.0];
    const V: [f64; 7] = [0.31, 0.45, 0.58, 0.75, 0.92, 1.30, 1.6];
    if i <= 0.0 {
        return 0.0;
    }
    if i < I[0] {
        return V[0] * (i / I[0]).powf(0.3);
    }
    let mut k = 0;
    while k < 5 && i > I[k + 1] {
        k += 1;
    }
    V[k] + (V[k + 1] - V[k]) * (i / I[k]).ln() / (I[k + 1] / I[k]).ln()
}

#[derive(Clone, Copy)]
struct Turns {
    n0: f64,
    n1: f64,
    n2: f64,
    fan_out: f64,
}

struct Read {
    written: f64, // fraction of each receiving core switched
    time: f64,    // switching time of the transmitting core
    current: f64, // loop current averaged over that time
}

const DT: f64 = 0.02;
const PULSE: f64 = 20.0;

/// Read a core holding a full ONE into `fan_out` empty cores.
fn transfer(a: &Params, b: &Params, t: Turns, rise: f64) -> Read {
    let (mut left, mut got, mut time, mut charge) = (a.flux, 0.0, 0.0, 0.0);
    let mut start = None;
    while time < PULSE && left > 0.0 {
        let drive = t.n0 * a.drive * ((time + DT / 2.0) / rise).min(1.0);
        time += DT;
        if drive <= a.threshold {
            continue;
        }
        start.get_or_insert(time - DT);
        let (mut lo, mut hi) = (0.0, (drive - a.threshold) / t.n1);
        let open = got < b.flux;
        let rate_a = |i: f64| a.flux * (drive - t.n1 * i - a.threshold) / a.switch_const;
        let rate_b = |i: f64| {
            if open && t.n2 * i > b.threshold {
                b.flux * (t.n2 * i - b.threshold) / b.switch_const
            } else {
                0.0
            }
        };
        for _ in 0..30 {
            let i = 0.5 * (lo + hi);
            let f = t.n1 * rate_a(i) - t.fan_out * t.n2 * rate_b(i) - diode_volts(i) * a.diode - i * a.resistance;
            if f > 0.0 {
                lo = i;
            } else {
                hi = i;
            }
        }
        left -= DT * rate_a(lo);
        got += DT * rate_b(lo);
        charge += DT * lo;
    }
    let span = time - start.unwrap_or(0.0);
    Read { written: (got / b.flux).min(1.0), time: span, current: charge / span }
}

/// Worst corner for passing a ONE, with every spread scaled by `w`.
/// Transmitter: little flux, weak drive, lossy loop. Receiver: large flux, hard to switch.
fn slow_corner(w: &[f64; NPAR], mid: &[f64; NPAR]) -> (Params, Params) {
    let a = Params::from(std::array::from_fn(|k| {
        let sign = if k == 0 || k == 3 { -1.0 } else { 1.0 };
        mid[k] * (1.0 + sign * w[k])
    }));
    let b = Params { flux: mid[0] * (1.0 + w[0]), threshold: a.threshold, switch_const: a.switch_const, ..a };
    (a, b)
}

/// Complete transfer: the receiver ends at least 99% switched.
fn works(w: &[f64; NPAR], mid: &[f64; NPAR], t: Turns) -> bool {
    let (a, b) = slow_corner(w, mid);
    transfer(&a, &b, t, 2.0).written >= 0.99
}

/// Largest value in [0, top] for which `ok` holds, assuming ok(0).
fn largest(top: f64, ok: impl Fn(f64) -> bool) -> f64 {
    let (mut lo, mut hi) = (0.0, top);
    for _ in 0..30 {
        let s = 0.5 * (lo + hi);
        if ok(s) {
            lo = s;
        } else {
            hi = s;
        }
    }
    lo
}

fn main() {
    // Table 9.2, N2 = 4, two receiving cores.
    let t = Turns { n0: 29.0, n1: 31.0, n2: 4.0, fan_out: 2.0 };

    println!("== check against the book's N2=4 design ==");
    let (a, b) = slow_corner(&BOOK, &MID);
    let r = transfer(&a, &b, t, 2.0);
    println!("slow corner: written {:.3}, switching {:.2} us (book 6 us)", r.written, r.time);
    // Book's fast case (T_AHmin): least A flux, most B flux, high drive, high loop drop.
    let mut fast = a;
    fast.drive = MID[3] * (1.0 + BOOK[3]);
    fast.threshold = MID[1] * (1.0 - BOOK[1]);
    fast.switch_const = MID[2] * (1.0 - BOOK[2]);
    let r = transfer(&fast, &b, t, 1.0);
    println!("high drive:  switching {:.2} us (book 5.54), loop current {:.3} A (book 0.107)", r.time, r.current);

    println!("\n== largest spread of each parameter alone, others at book spread ==");
    if !works(&BOOK, &MID, t) {
        println!("design fails at book spreads");
        return;
    }
    for k in 0..NPAR {
        let top = 0.99;
        let v = largest(top, |s| {
            let mut w = BOOK;
            w[k] = s;
            works(&w, &MID, t)
        });
        let more = if v > 0.98 { ">" } else { "" };
        println!("{:<13} +-{}{:.0}%   (book +-{:.0}%)", NAMES[k], more, 100.0 * v, 100.0 * BOOK[k]);
    }
    let all = largest(8.0, |s| works(&BOOK.map(|x| (x * s).min(0.95)), &MID, t));
    println!("all together: {all:.2} times the book spreads");

    println!("\n== higher diode drop, book spreads ==");
    for scale in [1.0, 1.5, 2.0, 3.0] {
        let mut mid = MID;
        mid[4] = scale;
        let fixed = works(&BOOK, &mid, t);
        // smallest read winding that restores transfer, N1 unchanged
        let n0 = (10..=200).find(|&n| works(&BOOK, &mid, Turns { n0: n as f64, ..t }));
        println!("drop x{scale}: original design {}, smallest N0 that works: {:?}", if fixed { "works" } else { "fails" }, n0);
    }
}
