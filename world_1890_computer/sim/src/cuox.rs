//! Copper oxide disc in the loop: forward curve, leakage and capacitance.
//! See MODEL.md. The unknown in each step is the junction current x; the diode
//! voltage v(x) and the loop current i = x + C dv/dt both rise with x.
use super::{diode_volts, Turns, BOOK, mid};

#[derive(Clone, Copy)]
pub struct Disc {
    pub area: f64, // cm2
    pub vk: f64,   // knee voltage, V
    pub rs: f64,   // forward slope resistance, ohm cm2
    pub cap: f64,  // uF/cm2
    pub rrev: f64, // reverse resistance, ohm cm2
}

/// Fit to Sams 1957 (0.5 V at 0.062 A/cm2, 0.6 V at 0.155) and the NBS figures.
pub const NOMINAL: Disc = Disc { area: 0.65, vk: 0.43, rs: 1.1, cap: 0.02, rrev: 11000.0 };

#[derive(Clone, Copy)]
pub enum Diode {
    /// The book's germanium curve, no leakage or capacitance (for checking).
    Germanium,
    Cuox(Disc),
    /// No diode: a plain bipolar winding loop (sense wire).
    Short,
    /// Silicon switching diode (1N4148 SPICE: IS 2.52 nA, N 1.752, RS 0.568 ohm), k = number in series; the argument is the capacitance of the stack in uF.
    Silicon(f64),
}

impl Diode {
    pub fn volts(&self, x: f64, k: f64) -> f64 {
        match *self {
            Diode::Germanium => {
                if x > 0.0 { k * diode_volts(x) } else { x * 1e7 }
            }
            Diode::Short => 0.0,
            Diode::Silicon(_) => {
                if x > 0.0 { k * (1.752 * 0.02585 * (1.0 + x / 2.52e-9).ln() + x * 0.568) } else { x * 1e7 }
            }
            Diode::Cuox(d) => {
                if x > 0.0 {
                    k * (d.vk * (1.0 - (-x / (0.005 * d.area)).exp()) + x * d.rs / d.area)
                } else {
                    x * d.rrev / d.area
                }
            }
        }
    }
    pub fn farads(&self) -> f64 {
        match *self {
            Diode::Germanium | Diode::Short => 0.0,
            Diode::Silicon(c) => c,
            Diode::Cuox(d) => d.cap * d.area, // uF
        }
    }
}

const DT: f64 = 0.02;

/// State of the diode and loop between steps.
struct Loop {
    d: Diode,
    k: f64, // forward drop multiplier
    r: f64,
    l: f64,
    v: f64,
    i: f64,
}

impl Loop {
    /// Solve one step. `emf(i)` is the net winding voltage driving current i; it
    /// must not rise with i. Returns the new loop current.
    fn step(&mut self, emf: impl Fn(f64) -> f64) -> f64 {
        let c = self.d.farads();
        let at = |x: f64| {
            let v = self.d.volts(x, self.k);
            (v, x + c * (v - self.v) / DT)
        };
        let (mut lo, mut hi) = (-3.0, 3.0);
        for _ in 0..50 {
            let x = 0.5 * (lo + hi);
            let (v, i) = at(x);
            if emf(i) - v - self.r * i - self.l * (i - self.i) / DT > 0.0 {
                lo = x;
            } else {
                hi = x;
            }
        }
        let (v, i) = at(lo);
        self.v = v;
        self.i = i;
        i
    }
}

/// Fraction of each B written when a full ONE is read; slow corner of the cores.
fn one(t: Turns, d: Diode, k: f64, l: f64) -> (f64, f64) {
    let phi_a = mid(0) * (1.0 - BOOK[0]);
    let phi_b = mid(0) * (1.0 + BOOK[0]);
    let f0 = mid(1) * (1.0 + BOOK[1]);
    let gs = mid(2) * (1.0 + BOOK[2]);
    let ip = mid(3) * (1.0 - BOOK[3]);
    let mut lp = Loop { d, k, r: mid(5) * (1.0 + BOOK[5]), l, v: 0.0, i: 0.0 };
    let (mut left, mut got, mut time) = (phi_a, 0.0, 0.0);
    while time < 20.0 && left > 0.0 {
        let drive = t.n0 * ip * ((time + DT / 2.0) / 2.0).min(1.0);
        time += DT;
        if drive <= f0 {
            continue;
        }
        let rate_a = |i: f64| (phi_a * (drive - t.n1 * i - f0) / gs).max(0.0);
        let open = got < phi_b;
        let rate_b = |i: f64| {
            if open && t.n2 * i > f0 { phi_b * (t.n2 * i - f0) / gs } else { 0.0 }
        };
        let i = lp.step(|i| t.n1 * rate_a(i) - t.fan_out * t.n2 * rate_b(i));
        left -= DT * rate_a(i);
        got += DT * rate_b(i);
    }
    ((got / phi_b).min(1.0), time)
}

/// Fraction of each B switched by one ZERO read.
fn zero(t: Turns, d: Diode, k: f64, l: f64, squareness: f64) -> f64 {
    let phi = mid(0) * (1.0 + BOOK[0]);
    let dphi = phi * (1.0 - squareness) / (1.0 + squareness);
    let fs = 5.0 * mid(1);
    let (f0p, gs) = (0.15, mid(2) * (1.0 - BOOK[2]));
    let ip = mid(3) * (1.0 + BOOK[3]);
    let mut lp = Loop { d, k, r: mid(5) * (1.0 - BOOK[5]), l, v: 0.0, i: 0.0 };
    let flux_a = |f: f64| dphi * (f / fs).clamp(0.0, 1.0);
    let (mut got, mut prev, mut time, mut worst) = (0.0f64, 0.0, 0.0, 0.0f64);
    while time < 4.0 {
        time += DT;
        let mmf = ip * t.n0 * time.min(1.0);
        let rate_b = |i: f64| {
            let f = t.n2 * i;
            if f > f0p { phi * (f - f0p) / gs }
            else if f < -f0p { phi * (f + f0p) / gs }
            else { 0.0 }
        };
        let i = lp.step(|i| t.n1 * (flux_a(mmf - t.n1 * i) - prev) / DT - t.fan_out * t.n2 * rate_b(i));
        prev = flux_a(mmf - t.n1 * i);
        got = (got + DT * rate_b(i)).max(0.0);
        worst = worst.max(got);
    }
    worst / phi
}

/// Inverse noise: one B is read in `tb` us and its N2 winding drives the loop
/// backwards. Returns the fraction of an empty A that gets written.
fn inverse(t: Turns, d: Diode, l: f64, tb: f64) -> f64 {
    let phi = mid(0) * (1.0 + BOOK[0]);
    let (f0p, gs) = (0.15, mid(2) * (1.0 - BOOK[2]));
    let mut lp = Loop { d, k: 1.0, r: mid(5) * (1.0 - BOOK[5]), l, v: 0.0, i: 0.0 };
    let (mut got, mut time) = (0.0, 0.0);
    while time < tb + 3.0 {
        time += DT;
        // half-sine voltage pulse carrying the whole flux of B
        let e = if time < tb {
            t.n2 * phi * std::f64::consts::PI / (2.0 * tb) * (std::f64::consts::PI * time / tb).sin()
        } else {
            0.0
        };
        let rate_a = |i: f64| {
            let f = t.n1 * i;
            if f > f0p { phi * (f - f0p) / gs } else { 0.0 }
        };
        let i = lp.step(|i| e - t.n1 * rate_a(i));
        got += DT * rate_a(i);
    }
    got / phi
}

/// Read winding limit: 1.5 times the book's 29 turns.
const N0_MAX: u32 = 45;
const SQ: f64 = 0.9;
const L: f64 = 10.0;
/// Inverse noise hits an A core once per cycle; below the restoring limit it dies out.
const INV_MAX: f64 = 0.05;

struct Result {
    n0: Option<u32>,
    zero: f64,
    inv: f64,
}

/// Design-rule test: forward drop +15% for ONE, -15% for ZERO.
fn test(d: Disc) -> Result {
    let base = Turns { n0: 29.0, n1: 31.0, n2: 4.0, fan_out: 2.0 };
    let dd = Diode::Cuox(d);
    let n0 = (20..=N0_MAX).find(|&n| one(Turns { n0: n as f64, ..base }, dd, 1.15, L).0 >= 0.99);
    let t = Turns { n0: n0.unwrap_or(N0_MAX) as f64, ..base };
    Result { n0, zero: zero(t, dd, 0.85, L, SQ), inv: inverse(t, dd, L, 2.5) }
}

fn passes(d: Disc) -> bool {
    let r = test(d);
    r.n0.is_some() && r.zero < 0.001 && r.inv < INV_MAX
}

/// Furthest value from `good` towards `far` that still passes (geometric bisection).
fn limit(good: f64, far: f64, make: impl Fn(f64) -> Disc) -> Option<f64> {
    if !passes(make(good)) {
        return None;
    }
    if passes(make(far)) {
        return Some(far);
    }
    let (mut lo, mut hi) = (good, far);
    for _ in 0..16 {
        let m = (lo * hi).sqrt();
        if passes(make(m)) { lo = m } else { hi = m }
    }
    Some(lo)
}

pub fn run() {
    let t = Turns { n0: 29.0, n1: 31.0, n2: 4.0, fan_out: 2.0 };
    println!("\n==== copper oxide ====");
    let (w, time) = one(t, Diode::Germanium, 1.15, 0.0);
    println!("solver check, germanium: written {w:.3}, {time:.2} us (main solver: 1.000, 6.44)");
    println!("solver check, germanium ZERO at L=0: {:.4} (main solver 0.0483)", zero(t, Diode::Germanium, 0.85, 0.0, 0.9));

    println!("\nnominal disc, L={L} uH, S={SQ}, N0 at most {N0_MAX}");
    println!("{:>9} {:>6} {:>9} {:>9}", "area cm2", "N0", "zero", "inverse");
    for area in [0.1, 0.2, 0.4, 0.65, 1.0, 2.0, 4.0, 8.0] {
        let r = test(Disc { area, ..NOMINAL });
        let n0 = r.n0.map_or("none".into(), |n| n.to_string());
        println!("{area:>9} {n0:>6} {:>9.4} {:>9.4}", r.zero, r.inv);
    }

    println!("\nlimits, one property at a time (others nominal); '-' = fails even at nominal");
    println!("{:>9} {:>9} {:>9} {:>10} {:>12}", "area cm2", "max knee", "max rs", "max uF/cm2", "min rrev");
    let show = |v: Option<f64>| v.map_or("-".into(), |x| format!("{x:.3}"));
    for area in [0.2, 0.4, 0.65, 1.0, 2.0] {
        let d = Disc { area, ..NOMINAL };
        println!(
            "{area:>9} {:>9} {:>9} {:>10} {:>12}",
            show(limit(d.vk, 3.0, |vk| Disc { vk, ..d })),
            show(limit(d.rs, 50.0, |rs| Disc { rs, ..d })),
            show(limit(d.cap, 2.0, |cap| Disc { cap, ..d })),
            show(limit(d.rrev, 1.0, |rrev| Disc { rrev, ..d })),
        );
    }
}
