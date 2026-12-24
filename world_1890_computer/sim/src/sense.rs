//! Sense chain for a core-plane memory: sense wire (diode-free loop with an injected emf) ->
//! three small cores S0..S2 of growing size -> logic core S3 (book constants) -> load core S4.
//! The plane itself is not simulated: its output is the book's worst-case ONE / ZERO
//! voltage (plane.rs) as a half-sine pulse, seen through the sense line resistance and inductance.
use super::cuox::{Diode, Disc, NOMINAL};
use super::net::{Core, Net};
use super::{BOOK, MID};

const DT: f64 = 0.02;
const PHASE: f64 = 14.0;
/// Width of the sense pulse, us.
const WS: f64 = 2.0;
const NC: usize = 5;
const ONE_V: f64 = 0.073;
const ZERO_V: f64 = 0.024;

#[derive(Clone, Copy, Debug)]
pub struct P {
    pub s: [f64; 3],   // linear scale of S0..S2 (area ~ s^2, path ~ s, threshold ~ s, Gs ~ s)
    pub ns: f64,       // sense turns on S0
    pub out: [f64; 3], // output turns of S0..S2
    pub inn: [f64; 3], // input turns of S1..S3
    pub fd: [f64; 3],  // clock drive on S0..S2, At
    pub rs: f64,       // sense line resistance, ohm
    pub ls: f64,       // sense line inductance, uH
    pub l: f64,        // inductance of the diode loops, uH
}

pub const START: P = P { s: [0.12, 0.3, 0.6], ns: 8.0, out: [60.0, 30.0, 20.0], inn: [13.0, 8.0, 4.0], fd: [6.5, 6.5, 6.5], rs: 2.0, ls: 3.0, l: 5.0 };

struct Rng(u64);
impl Rng {
    fn unit(&mut self) -> f64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        let x = self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11;
        x as f64 / (1u64 << 52) as f64 - 1.0
    }
}

fn build(p: &P, diode: Diode, seed: u64) -> (Net, Vec<f64>) {
    let mut rng = Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1);
    let mut u = |w: f64| if seed == 0 { 0.0 } else { w * rng.unit() };
    let scales = [p.s[0], p.s[1], p.s[2], 1.0, 1.0];
    let cores: Vec<Core> = scales
        .iter()
        .map(|&s| Core { flux: MID[0] * s * s * (1.0 + u(BOOK[0])), threshold: MID[1] * s * (1.0 + u(BOOK[1])), gs: MID[2] * s * (1.0 + u(BOOK[2])), squareness: 1.0 })
        .collect();
    let mut loops = vec![vec![(0, p.ns)]];
    for j in 0..3 {
        loops.push(vec![(j, p.out[j]), (j + 1, p.inn[j])]);
    }
    loops.push(vec![(3, 31.0), (4, 4.0)]);
    let m = loops.len();
    let mut net = Net::new(cores, loops, diode, 1.0, MID[5], p.l);
    net.diode[0] = Diode::Short;
    net.r[0] = p.rs * (1.0 + u(0.2));
    net.l[0] = p.ls;
    for j in 1..m {
        net.k[j] = 1.0 + u(BOOK[4]);
        net.r[j] = MID[5] * (1.0 + u(BOOK[5]));
    }
    let amps: Vec<f64> = (0..NC).map(|k| (if k < 3 { p.fd[k] } else { 29.0 * MID[3] }) * (1.0 + u(BOOK[3]))).collect();
    (net, amps)
}

/// Flux fraction of core k at the end of phase k (the phase in which it is set), plus peak input mmf / threshold.
pub fn run_peaks(p: &P, diode: Diode, seed: u64, vpeak: f64, verbose: bool) -> ([f64; NC], [f64; NC]) {
    run_wave(p, diode, seed, &|t| if t < WS { vpeak * (std::f64::consts::PI * t / WS).sin() } else { 0.0 }, verbose)
}

/// Same, with the injected sense emf (V) given as a function of time (us) in the first phase.
pub fn run_wave(p: &P, diode: Diode, seed: u64, wave: &dyn Fn(f64) -> f64, verbose: bool) -> ([f64; NC], [f64; NC]) {
    let (mut net, amps) = build(p, diode, seed);
    let nin = [0.0, p.inn[0], p.inn[1], p.inn[2], 4.0];
    let mut drive = vec![0.0; NC];
    let (mut out, mut pk) = ([0.0; NC], [0.0f64; NC]);
    for phase in 0..NC {
        let mut pi = vec![0.0f64; NC];
        for step in 0..(PHASE / DT) as usize {
            let t = (step as f64 + 0.5) * DT;
            let pulse = (t / 2.0).min(1.0).min((PHASE - 2.0 - t).max(0.0));
            for k in 0..NC {
                drive[k] = if k % 2 == (phase + 1) % 2 { amps[k] * pulse } else { 0.0 };
            }
            net.emf[0] = if phase == 0 { wave(t) } else { 0.0 };
            net.step(&drive, DT);
            for j in 0..NC {
                pi[j] = pi[j].max(net.i[j].abs());
            }
            for j in 1..NC {
                pk[j] = pk[j].max(nin[j] * net.i[j - 1].max(0.0) / net.cores[j].threshold);
            }
        }
        out[phase] = net.phi[phase] / net.cores[phase].flux;
        if verbose {
            println!("  phase {phase}: flux frac {:?}  peak loop mA {:?}", net.phi.iter().zip(&net.cores).map(|(f, c)| (f / c.flux * 1000.0).round() / 1000.0).collect::<Vec<_>>(), pi.iter().map(|x| (x * 1e4).round() / 10.0).collect::<Vec<_>>());
        }
    }
    (out, pk)
}

pub fn run(p: &P, diode: Diode, seed: u64, vpeak: f64) -> f64 {
    run_peaks(p, diode, seed, vpeak, false).0[NC - 1]
}

/// Smallest sense peak (V) giving at least `frac` at the output (None if even 0.4 V fails).
pub fn threshold_v(p: &P, diode: Diode, seed: u64, frac: f64) -> Option<f64> {
    if run(p, diode, seed, 0.4) < frac {
        return None;
    }
    let (mut lo, mut hi) = (0.0, 0.4);
    for _ in 0..9 {
        let m = 0.5 * (lo + hi);
        if run(p, diode, seed, m) >= frac {
            hi = m;
        } else {
            lo = m;
        }
    }
    Some(hi)
}

/// (ONE headroom, ZERO headroom) over the given builds: 73 mV / (largest peak needed for a full
/// output), and (smallest peak that leaks 10%) / 24 mV.
pub fn window(p: &P, diode: Diode, seeds: &[u64]) -> (f64, f64) {
    let mut vfull: f64 = 0.0;
    let mut vleak: f64 = f64::INFINITY;
    for &s in seeds {
        match threshold_v(p, diode, s, 0.9) {
            Some(v) => vfull = vfull.max(v),
            None => return (0.0, 0.0),
        }
        vleak = vleak.min(threshold_v(p, diode, s, 0.1).unwrap_or(0.0));
    }
    (ONE_V / vfull, vleak / ZERO_V)
}

pub fn dio(name: &str) -> Diode {
    match name {
        "ge" => Diode::Germanium,
        "cu1" => Diode::Cuox(Disc { area: 1.0, ..NOMINAL }),
        "cu3" => Diode::Cuox(Disc { area: 3.0, ..NOMINAL }),
        // galena-like point contact: low knee, high series resistance, poor back resistance (ohm cm2 scaled to area 1)
        "gal" => Diode::Cuox(Disc { area: 1.0, vk: 0.15, rs: 40.0, cap: 0.0001, rrev: 4000.0 }),
        "galgood" => Diode::Cuox(Disc { area: 1.0, vk: 0.15, rs: 40.0, cap: 0.0001, rrev: 40000.0 }),
        "galbad" => Diode::Cuox(Disc { area: 1.0, vk: 0.25, rs: 100.0, cap: 0.0001, rrev: 1500.0 }),
        _ => Diode::Cuox(Disc { area: 0.2, ..NOMINAL }),
    }
}

fn score(p: &P, d: Diode) -> f64 {
    let (all, pk) = run_peaks(p, d, 0, ONE_V, false);
    if all[NC - 1] < 0.9 {
        return 0.08 * all.iter().map(|x| x.min(1.0)).sum::<f64>() + 0.02 * pk.iter().map(|x| x.min(1.2)).sum::<f64>();
    }
    let (a, b) = window(p, d, &[0]);
    1.0 + a.min(b)
}

fn clampp(mut p: P) -> P {
    for k in 0..3 {
        p.s[k] = p.s[k].clamp(0.05, 1.0);
        p.out[k] = p.out[k].round().clamp(1.0, 80.0);
        p.inn[k] = p.inn[k].round().clamp(1.0, 40.0);
        p.fd[k] = p.fd[k].clamp(0.1, 6.5);
    }
    p.ns = p.ns.round().clamp(1.0, 40.0);
    p.rs = p.rs.clamp(0.2, 50.0);
    p.l = p.l.clamp(0.5, 100.0);
    p
}

pub fn search(name: &str, rs: f64, ls: f64) {
    let d = dio(name);
    let mut best = P { rs, ls, ..START };
    let mut bs = score(&best, d);
    let mut rng = Rng(0xC0FFEE ^ (rs * 1000.0) as u64);
    for it in 0..2500 {
        let mut q = best;
        let w = if it < 1200 { 0.5 } else { 0.2 };
        for _ in 0..1 + (it % 3) {
            let k = (rng.unit().abs() * 2.99) as usize;
            let g = 1.0 + w * rng.unit();
            match (rng.unit().abs() * 6.99) as u32 {
                0 => q.s[k] *= g,
                1 => q.out[k] *= g,
                2 => q.inn[k] *= g,
                3 => q.fd[k] *= g,
                4 => q.ns *= g,
                5 => q.l *= g,
                _ => {}
            }
        }
        let q = clampp(q);
        let s = score(&q, d);
        if s > bs {
            best = q;
            bs = s;
            println!("it {it}: score {bs:.3} {best:?}");
        }
    }
    println!("{name} sense line {rs} ohm {ls} uH: best score {bs:.3}");
    println!("  {best:?}");
    run_peaks(&best, d, 0, ONE_V, true);
    let (a, b) = window(&best, d, &[0]);
    println!("  nominal window: ONE headroom {a:.2}x  ZERO headroom {b:.2}x");
    let mut worst = (f64::INFINITY, f64::INFINITY);
    let mut pass = 0;
    let n = 30;
    for s in 1..=n {
        let (a, b) = window(&best, d, &[s]);
        worst = (worst.0.min(a), worst.1.min(b));
        if a >= 1.0 && b >= 1.0 {
            pass += 1;
        }
    }
    println!("  {n} random builds at book spreads: {pass} pass; worst ONE headroom {:.2}x, worst ZERO headroom {:.2}x", worst.0, worst.1);
}

pub fn run_search() {
    let args: Vec<String> = std::env::args().skip(3).collect();
    let name = args.get(0).map(|s| s.as_str()).unwrap_or("ge");
    let rs: f64 = args.get(1).and_then(|s| s.parse().ok()).unwrap_or(2.0);
    let ls: f64 = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(3.0);
    search(name, rs, ls);
}

pub fn report() {
    let d = dio("ge");
    println!("start point at 73 mV:");
    run_peaks(&START, d, 0, ONE_V, true);
}

/// The germanium-optimised 0.7 ohm design with another diode (default cu3), to see where it breaks.
pub fn try_ge_design() {
    let args: Vec<String> = std::env::args().skip(3).collect();
    let d = dio(args.get(0).map(|s| s.as_str()).unwrap_or("cu3"));
    let p = P { s: [0.16920565733501663, 0.6215397584109723, 0.8531867745194515], ns: 4.0, out: [80.0, 80.0, 63.0], inn: [17.0, 10.0, 4.0], fd: [6.5, 6.5, 6.5], rs: 0.7, ls: 1.0, l: 0.5 };
    for v in [0.073, 0.15, 0.4] {
        println!("peak {:.0} mV:", v * 1e3);
        run_peaks(&p, d, 0, v, true);
    }
}
