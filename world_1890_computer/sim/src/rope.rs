//! Core-rope ROM word group (no data diodes). A rope core R is read by a clock drive pulse (reset direction). Every
//! sense wire that passes THROUGH R (a stored 1) is one loop: 1 turn on R, no diode, wire resistance, and the input
//! winding (ns turns) of the first sense core S0 of that bit. A wire that bypasses R has no coupling and is not modelled.
//! Each sense wire also passes through `nu` unselected rope cores, lumped as one core U with multiplicity nu (1 turn),
//! starting at ZERO or ONE; their flux must stay put (a disturb above 5 % corrupts the stored word).
//! Pass: every S0 ends at ONE (>= 0.95), R ends at ZERO (<= 0.05), every U moves less than 0.05.
use super::cuox::Diode;
use super::net::{Core, Net};
use super::{BOOK, MID};

const DT: f64 = 0.02;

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

fn pulse(t: f64, len: f64) -> f64 {
    if t < 0.0 || t > len { 0.0 } else { t.min(1.0).min((len - t).max(0.0)) }
}

#[derive(Clone, Copy, Debug)]
pub struct P {
    pub k: usize,   // sense wires through R (ones in the word group)
    pub fr: f64,    // flux of R relative to a logic core
    pub dw: f64,    // drive on R (At)
    pub tr: f64,    // pulse length (us)
    pub rl: f64,    // loop resistance (ohm)
    pub ll: f64,    // loop inductance (uH)
    pub s: f64,     // scale of S0 (flux s^2, threshold s, Gs s)
    pub ns: f64,    // turns on S0
    pub nu: f64,    // unselected rope cores per wire
    pub u_one: bool,// unselected cores start at ONE (else ZERO)
}

#[derive(Clone, Copy, Debug)]
pub struct R {
    pub s0: f64,    // smallest S0 flux fraction
    pub left: f64,  // flux left in R
    pub dist: f64,  // largest flux move of an unselected core
    pub ipk: f64,
}

impl R {
    pub fn margin(&self) -> f64 {
        (self.s0.min(1.0 - self.left) - 0.95).min(0.05 - self.dist)
    }
}

pub fn cycle(p: &P, seed: u64, w: f64) -> R {
    let mut rng = Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1);
    let mut u = |x: f64| if seed == 0 { 0.0 } else { w * x * rng.unit() };
    let mut mk = |flux: f64, f0: f64, gs: f64| Core { flux: flux * (1.0 + u(BOOK[0])), threshold: f0 * (1.0 + u(BOOK[1])), gs: gs * (1.0 + u(BOOK[2])), squareness: 0.9 };
    let mut cores = vec![mk(MID[0] * p.fr, MID[1], MID[2])];
    for _ in 0..p.k {
        cores.push(mk(MID[0] * p.s * p.s, MID[1] * p.s, MID[2] * p.s));
    }
    for _ in 0..p.k {
        cores.push(mk(MID[0] * p.fr, MID[1], MID[2]));
    }
    let k = p.k;
    let loops: Vec<Vec<(usize, f64)>> = (0..k).map(|b| vec![(0usize, 1.0), (1 + b, p.ns), (1 + k + b, 1.0)]).collect();
    let sel: Option<(f64, f64, f64)> = std::env::var("SEL_AREA").ok().and_then(|a| a.parse().ok()).map(|a| (a, std::env::var("SEL_N").ok().and_then(|v| v.parse().ok()).unwrap_or(4.0), std::env::var("SEL_V").ok().and_then(|v| v.parse().ok()).unwrap_or(1.0)));
    let mut loops = loops;
    if let Some((_, n, _)) = sel { loops.push(vec![(0usize, -n)]); }
    let mut net = Net::new(cores, loops, Diode::Short, 1.0, p.rl, p.ll);
    if let Some((a, _, _)) = sel {
        net.diode[k] = Diode::Cuox(super::cuox::Disc { area: a, ..super::cuox::NOMINAL });
        net.r[k] = 0.3;
        net.l[k] = 0.5;
    }
    for b in 0..k {
        net.r[b] = p.rl * (1.0 + u(0.2));
        net.mult[1 + k + b] = p.nu;
    }
    net.phi[0] = net.cores[0].flux;
    let u0: Vec<f64> = (0..k).map(|b| if p.u_one { net.cores[1 + k + b].flux } else { 0.0 }).collect();
    for b in 0..k {
        net.phi[1 + k + b] = u0[b];
    }
    let dw = p.dw * (1.0 + u(0.111));
    let mut drive = vec![0.0; 1 + 2 * k];
    let mut ipk: f64 = 0.0;
    let mut sipk: f64 = 0.0;
    if false { let _ = sipk; }
    for st in 0..((p.tr + 10.0) / DT) as usize {
        let t = (st as f64 + 0.5) * DT;
        drive[0] = if sel.is_some() { 0.0 } else { dw * pulse(t, p.tr) };
        if let Some((_, _, v)) = sel { net.emf[k] = v * pulse(t, p.tr); }
        net.step(&drive, DT);
        for b in 0..k {
            ipk = ipk.max(net.i[b].abs());
        }
        if sel.is_some() { sipk = sipk.max(net.i[k]); }
    }
    let mut r = R { s0: 1.0, left: net.phi[0] / net.cores[0].flux, dist: 0.0, ipk: if sel.is_some() { sipk } else { ipk } };
    for b in 0..k {
        r.s0 = r.s0.min(net.phi[1 + b] / net.cores[1 + b].flux);
        r.dist = r.dist.max(((net.phi[1 + k + b] - u0[b]) / net.cores[1 + k + b].flux).abs());
    }
    r
}

pub fn run() {
    let args: Vec<String> = std::env::args().skip(3).collect();
    let arg = |k: &str, d: f64| args.iter().find_map(|a| a.strip_prefix(&format!("{k}=")).and_then(|v| v.parse().ok())).unwrap_or(d);
    let mut p = P { k: arg("k", 8.0) as usize, fr: arg("fr", 1.0), dw: arg("dw", 3.26), tr: arg("tr", 12.0), rl: arg("rl", 0.7), ll: arg("ll", 1.0), s: arg("s", 0.169), ns: arg("ns", 4.0), nu: arg("nu", 255.0), u_one: arg("uone", 0.0) > 0.5 };
    let wspread = arg("w", 1.0);
    let n = arg("n", 24.0) as usize;
    if args.iter().any(|a| a == "scan") {
        println!("rope core read: S0 scale {} ns {} loop {} ohm {} uH, unselected cores per wire {}", p.s, p.ns, p.rl, p.ll, p.nu);
        println!("{:>4} {:>5} {:>6} {:>7} {:>9} {:>9} {:>9} {:>8}", "k", "fr", "dw", "uone", "pass x1", "pass x1.5", "worst m", "I pk A");
        for &fr in &[1.0, 2.0, 3.2, 5.0] {
            for &k in &[1usize, 8, 32, 64] {
                for &uone in &[false, true] {
                    p.k = k;
                    p.fr = fr;
                    p.u_one = uone;
                    // drive scaled with the sum of the loop loads: search a drive that works for the nominal build
                    let mut best = (f64::MIN, 0.0);
                    let mut dw = 1.0;
                    while dw < 40.0 {
                        p.dw = dw;
                        let m = cycle(&p, 0, 1.0).margin();
                        if m > best.0 { best = (m, dw); }
                        dw *= 1.1;
                    }
                    p.dw = best.1;
                    let pass = |w: f64| (1..=n as u64).filter(|&s| cycle(&p, s, w).margin() >= 0.0).count();
                    let worst = (1..=n as u64).map(|s| cycle(&p, s, 1.0).margin()).fold(f64::MAX, f64::min);
                    let ipk = cycle(&p, 0, 1.0).ipk;
                    println!("{:>4} {:>5.1} {:>6.2} {:>7} {:>6}/{} {:>6}/{} {:>9.3} {:>8.3}", k, fr, p.dw, uone, pass(1.0), n, pass(1.5), n, worst, ipk);
                }
            }
        }
        return;
    }
    let r = cycle(&p, args.iter().find_map(|a| a.strip_prefix("seed=").and_then(|v| v.parse().ok())).unwrap_or(0), wspread);
    println!("{r:?} margin {:.3}", r.margin());
}
