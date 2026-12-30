//! ONE-transfer tolerance study of the single-diode magnetic pulse-amplifier loop,
//! Meyerhoff (ed.), Digital Applications of Magnetic Devices, 1960, ch. 9.
//! Units: A, V, ohm, ampere-turn, microsecond, microweber.
//!
//! Core: dphi/dt = phi_s * (F - F0) / Gs until the flux is used up (eq. 9.3).
//! Loop: N1*vA = nB*N2*vB + Vd(I) + I*R;  node: N0*I0 = N1*I + F_A.
//!
//! ZERO read (fig. 9.5): the core is a reversible linear inductance, with flux
//! (1-S)/(1+S)*phi_s reached at F_S = 5*F0, returning when the drive is removed.
//!
//! NOT modelled: inverse noise, diode leakage and capacitance; inductance only
//! in the ZERO read.

mod chain;
mod cuox;
mod gate;
mod lsm;
mod matrix;
mod seltrans;
mod lines;
mod nativemap;
mod rom;
mod rope;
mod rung2;
mod clockdrv;
mod sinedrv;
mod rung1;
mod contact;
mod ring;
mod net;
mod netcount;
mod plane;
mod sense;

#[derive(Clone, Copy)]
struct Params {
    flux: f64,         // saturation flux of one core
    threshold: f64,    // F0
    switch_const: f64, // Gs
    drive: f64,        // read current peak
    diode: f64,        // multiplier on the mean diode curve
    resistance: f64,   // loop copper
    inductance: f64,   // uH in series in the loop
}

const NPAR: usize = 6;
const NAMES: [&str; NPAR] = ["flux", "threshold", "switch const", "drive", "diode drop", "resistance"];
/// Middle value and half-width (fraction): core table A.1, drive sec. 9.7, diode fig. A.9.
const MID: [f64; NPAR] = [0.320, 0.210, 0.5075, 0.1125, 1.0, 1.75];
/// MID with the demo core scale applied (env DEMO_KPHI flux, DEMO_KF threshold, DEMO_KGS switching constant; default 1).
pub fn mid(i: usize) -> f64 {
    static K: std::sync::OnceLock<[f64; 4]> = std::sync::OnceLock::new();
    let k = K.get_or_init(|| {
        let g = |n: &str| std::env::var(n).ok().and_then(|v| v.parse().ok()).unwrap_or(1.0);
        [g("DEMO_KPHI"), g("DEMO_KF"), g("DEMO_KGS"), g("DEMO_KR")]
    });
    match i { 0 => MID[0] * k[0], 1 => MID[1] * k[1], 2 => MID[2] * k[2], 5 => MID[5] * k[3], _ => MID[i] }
}
const BOOK: [f64; NPAR] = [0.078, 0.048, 0.074, 0.111, 0.15, 0.43];

impl Params {
    fn from(v: [f64; NPAR]) -> Self {
        Params { flux: v[0], threshold: v[1], switch_const: v[2], drive: v[3], diode: v[4], resistance: v[5], inductance: 0.0 }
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

/// Read a core holding fraction `x` of a ONE into `fan_out` empty cores.
fn transfer(a: &Params, b: &Params, t: Turns, rise: f64, x: f64) -> Read {
    let (mut left, mut got, mut time, mut charge) = (x * a.flux, 0.0, 0.0, 0.0);
    let mut start = None;
    let mut prev = 0.0;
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
            let f = t.n1 * rate_a(i)
                - t.fan_out * t.n2 * rate_b(i)
                - diode_volts(i) * a.diode
                - i * a.resistance
                - a.inductance * (i - prev) / DT;
            if f > 0.0 {
                lo = i;
            } else {
                hi = i;
            }
        }
        left -= DT * rate_a(lo);
        got += DT * rate_b(lo);
        charge += DT * lo;
        prev = lo;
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
    transfer(&a, &b, t, 2.0, 1.0).written >= 0.99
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

/// Fraction of each receiving core switched by ONE read of a core holding ZERO.
/// `squareness` S of the transmitter, `inductance` (uH) in series in the loop.
fn zero_noise(t: Turns, squareness: f64, inductance: f64, diode: f64) -> f64 {
    // Worst case: stiff drive, soft receiver (noise threshold F0p), low loss.
    let phi = MID[0] * (1.0 + BOOK[0]);
    let dphi = phi * (1.0 - squareness) / (1.0 + squareness);
    let fs = 5.0 * MID[1];
    let (f0p, gs) = (0.15, MID[2] * (1.0 - BOOK[2]));
    let drive = MID[3] * (1.0 + BOOK[3]) * t.n0;
    let r = MID[5] * (1.0 - BOOK[5]);
    let flux_a = |f: f64| dphi * (f / fs).clamp(0.0, 1.0);
    let (mut got, mut i, mut prev, mut time) = (0.0, 0.0, 0.0, 0.0);
    while time < 4.0 {
        time += DT;
        let mmf = drive * (time / 1.0).min(1.0); // 1 us rise
        let loop_volts = |j: f64| {
            let vb = if t.n2 * j > f0p { phi * (t.n2 * j - f0p) / gs } else { 0.0 };
            t.n1 * (flux_a(mmf - t.n1 * j) - prev) / DT
                - t.fan_out * t.n2 * vb
                - diode_volts(j) * diode * (1.0 - BOOK[4])
                - j * r
                - inductance * (j - i) / DT
        };
        // diode: no reverse current
        let (mut lo, mut hi) = (0.0, 2.0);
        for _ in 0..40 {
            let m = 0.5 * (lo + hi);
            if loop_volts(m) > 0.0 {
                lo = m;
            } else {
                hi = m;
            }
        }
        i = lo;
        prev = flux_a(mmf - t.n1 * i);
        if t.n2 * i > f0p {
            got += DT * phi * (t.n2 * i - f0p) / gs;
        }
    }
    got / phi
}

/// Largest weak signal that shrinks when passed to the next core (restoring region).
fn restoring_limit(t: Turns, diode: f64) -> f64 {
    let mut mid = MID;
    mid[4] = diode;
    // Favourable to noise: full stiff drive, low diode drop.
    let mut w = BOOK.map(|x| -x);
    w[5] = -BOOK[5];
    let (a, b) = slow_corner(&w, &mid);
    largest(1.0, |x| x < 1e-6 || transfer(&a, &b, t, 1.0, x).written < x)
}

fn main() {
    if std::env::args().nth(1).as_deref() == Some("ring") {
        ring::run();
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("contact") { contact::run_contact_main(); return; }
    if std::env::args().nth(1).as_deref() == Some("relay") { contact::run_relay_main(); return; }
    if std::env::args().nth(1).as_deref() == Some("rung1") {
        rung1::run();
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("sinedrv") { sinedrv::run(); return; }
    if std::env::args().nth(1).as_deref() == Some("clockdrv") {
        clockdrv::run();
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("rung2") {
        rung2::run();
        return;
    }
    if std::env::args().nth(1).as_deref() == Some("chain") {
        match std::env::args().nth(2).as_deref() {
            Some("check") => {
                chain::check_solver();
                chain::robustness();
            }
            Some("wide") => chain::wide(&[40.0, 60.0, 100.0]),
            Some("margins") => gate::margins(),
            Some("loosen") => gate::loosen(),
            Some("combined") => gate::combined(),
            Some("between") => gate::between(),
            Some("adder") => gate::adder_report(),
            Some("adder2") => gate::adder_search(),
            Some("adder3") => gate::adder_debug(),
            Some("adder4") => gate::adder_tune(),
            Some("adder5") => gate::adder_free(),
            Some("adder6") => gate::adder_opt(),
            Some("adder7") => gate::adder_buf(),
            Some("corematerial") => gate::core_material(),
            Some("corematerial3") => gate::core_material_drive(),
            Some("coresquare") => gate::core_squareness(),
            Some("corematerial2") => gate::core_material_turns(),
            Some("demoscan") => gate::demo_scan(),
            Some("adder8") => gate::adder_buf_debug(),
            Some("memory") => gate::memory_report(),
            Some("register") => gate::register_report(),
            Some("clockshape") => gate::clock_shape(),
            Some("clockspeed") => gate::clock_speed(),
            Some("clockdrive") => gate::clock_drive(),
            Some("count") => {
                let a: Vec<String> = std::env::args().skip(3).collect();
                netcount::run(&a[0], a.get(1).map(|x| x.as_str()) != Some("raw"));
            }
            Some("native") => {
                let a: Vec<String> = std::env::args().skip(3).collect();
                nativemap::run(&a[0]);
            }
            Some("plane") => plane::run(),
            Some("lsm") => lsm::run(),
            Some("rom") => rom::run(),
            Some("rope") => rope::run(),
            Some("matrix") => matrix::run(),
            Some("seltrans") => seltrans::run(),
            Some("lines") => lines::run(),
        Some("drvskew") => lines::run_skew(),
            Some("sense") => sense::report(),
            Some("sensetry") => sense::try_ge_design(),
            Some("sensesearch") => sense::run_search(),
            Some("sorting") => gate::sorting(),
            Some("gatetail") => gate::gatetail(),
            Some("fanout") => gate::fanout(),
            Some("narrow") => chain::wide(&[10.0, 25.0]),
            Some("gate") => gate::report(&std::env::args().skip(3).collect::<Vec<_>>()),
            _ => chain::report(),
        }
        return;
    }
    // Table 9.2, N2 = 4, two receiving cores.
    let t = Turns { n0: 29.0, n1: 31.0, n2: 4.0, fan_out: 2.0 };

    println!("== check against the book's N2=4 design ==");
    let (a, b) = slow_corner(&BOOK, &MID);
    let r = transfer(&a, &b, t, 2.0, 1.0);
    println!("slow corner: written {:.3}, switching {:.2} us (book 6 us)", r.written, r.time);
    // Book's fast case (T_AHmin): least A flux, most B flux, high drive, high loop drop.
    let mut fast = a;
    fast.drive = MID[3] * (1.0 + BOOK[3]);
    fast.threshold = MID[1] * (1.0 - BOOK[1]);
    fast.switch_const = MID[2] * (1.0 - BOOK[2]);
    let r = transfer(&fast, &b, t, 1.0, 1.0);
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

    println!("\n== ZERO reads: fraction of B switched per read, N0=29 ==");
    println!("{:<6} {:>8} {:>8} {:>8} {:>8}", "S", "L=0 uH", "L=3", "L=10", "L=20");
    for sq in [0.95, 0.90, 0.80, 0.70] {
        print!("{sq:<6}");
        for l in [0.0, 3.0, 10.0, 20.0] {
            print!(" {:>8.4}", zero_noise(t, sq, l, 1.0));
        }
        println!();
    }
    println!("\n== weak signal shrinks in the next core if below this fraction ==");
    for scale in [1.0, 2.0, 3.0] {
        let n0 = (10..=200).find(|&n| {
            let mut mid = MID;
            mid[4] = scale;
            works(&BOOK, &mid, Turns { n0: n as f64, ..t })
        });
        let n0 = n0.unwrap() as f64;
        let u = Turns { n0, ..t };
        println!(
            "drop x{scale}, N0={n0}: restoring below {:.2}; ZERO noise per read (S=0.9, L=0) {:.4}",
            restoring_limit(u, scale),
            zero_noise(u, 0.9, 0.0, scale)
        );
    }

    println!("\n== ONE transfer with series inductance (book spreads), smallest N0 ==");
    for l in [0.0, 3.0, 10.0, 20.0] {
        let (a, b) = slow_corner(&BOOK, &MID);
        let (a, b) = (Params { inductance: l, ..a }, b);
        let n0 = (10..=200).find(|&n| transfer(&a, &b, Turns { n0: n as f64, ..t }, 2.0, 1.0).written >= 0.99);
        match n0 {
            Some(n) => println!(
                "L={l:>4} uH: N0={n}, ZERO noise per read at that N0 (S=0.9): {:.4}",
                zero_noise(Turns { n0: n as f64, ..t }, 0.9, l, 1.0)
            ),
            None => println!("L={l:>4} uH: no N0 up to 200 works"),
        }
    }
    cuox::run();
}
