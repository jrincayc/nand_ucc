//! One ROM word core driving K parallel diode branches (ROM.md, option R2: 16 branches).
//! The word core W (stored ONE = selected) is read by the clock (reset direction). Each populated bit has its own
//! loop: n1 turns on W, a diode, n2 turns on the receiver core. Physically the K branches share ONE n1-turn winding
//! on W in parallel; in this simulator each branch loop carries the same n1 turns, which gives the same emf per
//! branch and the same total mmf on W (n1 x the sum of the branch currents). The shared winding resistance is
//! folded into each branch as K x the winding resistance (exact when all branches carry the same current).
//! Unpopulated bits have no branch; the 4,095 other words' reverse-biased diodes are not modelled.
use super::cuox::Diode;
use super::net::{Core, Net};
use super::sense::dio;
use super::{BOOK, MID};

const DT: f64 = 0.02;

#[derive(Clone, Copy, Debug)]
pub struct P {
    pub k: usize,    // branches (populated bits of the word)
    pub fw: f64,     // flux of W relative to a logic core
    pub n1: f64,     // turns of the output winding on W
    pub n2: f64,     // turns on each receiver
    pub dw: f64,     // read drive on W (At)
    pub rb: f64,     // resistance of one branch (ohm), shared winding included
    pub lb: f64,     // inductance of one branch (uH)
    pub tr: f64,     // pulse length (us)
    pub sq: f64,
    pub td: f64,     // drive spread
    pub fr: f64,     // receiver flux relative to a logic core
}

pub const START: P = P { k: 16, fw: 8.0, n1: 8.0, n2: 6.0, dw: 12.0, rb: 1.5, lb: 10.0, tr: 12.0, sq: 0.9, td: 0.111, fr: 1.0 };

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

#[derive(Clone, Copy, Debug, Default)]
pub struct R {
    pub recv: f64,  // smallest final flux fraction of a receiver (must be ONE)
    pub left: f64,  // flux fraction left in W (must be ZERO)
    pub ipk: f64,   // peak branch current (A)
    pub fpk: f64,   // peak receiver mmf / threshold
    pub itot: f64,  // peak total current in the word core's output winding (A)
}

impl R {
    pub fn margin(&self) -> f64 {
        let a = self.recv.min(1.0 - self.left) - 0.95;
        // the output winding of W carries the sum of the branch currents: limit 0.8 A (heavy stock wire)
        let imax: f64 = std::env::var("ROM_IMAX").ok().and_then(|v| v.parse().ok()).unwrap_or(1e9);
        a.min(0.8 - self.itot).min(if imax < 1e8 { (imax - self.ipk) / imax } else { 1.0 })
    }
}

pub fn cycle(p: &P, diode: Diode, seed: u64, w: f64, verbose: bool) -> R {
    let mut rng = Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1);
    let mut u = |x: f64| if seed == 0 { 0.0 } else { w * x * rng.unit() };
    let mut mk = |flux: f64, f0: f64, gs: f64| Core { flux: flux * (1.0 + u(BOOK[0])), threshold: f0 * (1.0 + u(BOOK[1])), gs: gs * (1.0 + u(BOOK[2])), squareness: p.sq };
    // the word core is larger: flux fw x, threshold and Gs of a logic core scaled so that the
    // number of ampere-turns per unit of switched flux stays that of a logic core (same material, larger section)
    let mut cores = vec![mk(MID[0] * p.fw, MID[1], MID[2])];
    for _ in 0..p.k {
        cores.push(mk(MID[0] * p.fr, MID[1], MID[2]));
    }
    let nc = cores.len();
    let loops: Vec<Vec<(usize, f64)>> = (0..p.k).map(|b| vec![(0usize, p.n1), (1 + b, p.n2)]).collect();
    let mut loops = loops;
    let nleak: f64 = std::env::var("ROM_LEAK").ok().and_then(|v| v.parse().ok()).unwrap_or(0.0);
    let leak_d = if nleak > 0.0 {
        Some(match diode {
            Diode::Cuox(d) => Diode::Cuox(super::cuox::Disc { area: d.area * nleak, ..d }),
            _ => Diode::Cuox(super::cuox::Disc { area: nleak, vk: 0.3, rs: 1.0, cap: 0.0, rrev: 1.0e7 }),
        })
    } else { None };
    if leak_d.is_some() {
        for b in 0..p.k { loops.push(vec![(1 + b, p.n2)]); }
    }
    let mut net = Net::new(cores, loops, diode, 1.0, p.rb, p.lb);
    if let Some(ld) = leak_d {
        for b in 0..p.k { net.diode[p.k + b] = ld; net.r[p.k + b] = 0.1; net.l[p.k + b] = 0.1; }
    }
    for b in 0..p.k {
        net.r[b] = p.rb * (1.0 + u(0.2));
        net.k[b] = 1.0 + u(0.1);
    }
    net.phi[0] = net.cores[0].flux;
    let dw = p.dw * (1.0 + u(p.td));
    let mut r = R { recv: 1.0, left: 0.0, ipk: 0.0, fpk: 0.0, itot: 0.0 };
    let mut drive = vec![0.0; nc];
    let steps = ((p.tr + 8.0) / DT) as usize;
    for k in 0..steps {
        let t = (k as f64 + 0.5) * DT;
        drive[0] = dw * pulse(t, p.tr);
        net.step(&drive, DT);
        r.itot = r.itot.max((0..p.k).map(|b| net.i[b]).sum::<f64>());
        for b in 0..p.k {
            r.ipk = r.ipk.max(net.i[b]);
            r.fpk = r.fpk.max(p.n2 * net.i[b] / net.cores[1 + b].threshold);
        }
        if verbose && k % 50 == 0 {
            println!("t={t:5.2} W={:.3} i0={:+.3} A R0={:.3}", net.phi[0] / net.cores[0].flux, net.i[0], net.phi[1] / net.cores[1].flux);
        }
    }
    r.left = net.phi[0] / net.cores[0].flux;
    for b in 0..p.k {
        r.recv = r.recv.min(net.phi[1 + b] / net.cores[1 + b].flux);
    }
    r
}

pub fn builds(p: &P, d: Diode, n: u64, w: f64) -> (usize, f64) {
    let mut pass = 0;
    let mut worst = f64::INFINITY;
    for s in 1..=n {
        let m = cycle(p, d, s, w, false).margin();
        if m >= 0.0 { pass += 1 }
        worst = worst.min(m);
    }
    (pass, worst)
}

fn score(p: &P, d: Diode) -> f64 {
    let m0 = cycle(p, d, 0, 1.0, false).margin();
    let (pass, worst) = builds(p, d, 12, 1.0);
    let (pass2, _) = builds(p, d, 12, 1.5);
    m0.min(0.5) + pass as f64 + 0.5 * pass2 as f64 + worst.max(-1.0)
}

fn set(p: &mut P, k: &str, v: f64) {
    match k {
        "k" => p.k = v as usize,
        "fw" => p.fw = v,
        "n1" => p.n1 = v,
        "n2" => p.n2 = v,
        "dw" => p.dw = v,
        "rb" => p.rb = v,
        "lb" => p.lb = v,
        "tr" => p.tr = v,
        "sq" => p.sq = v,
        "fr" => p.fr = v,
        "nin" | "ninh" | "r" | "l" | "drv" | "fd" => {}
        _ => panic!("unknown parameter {k}"),
    }
}

fn search(p0: &P, d: Diode, iters: usize, seed: u64) -> P {
    let mut rng = Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1);
    let mut p = *p0;
    let mut s = score(&p, d);
    for it in 0..iters {
        let mut q = p;
        let which = ((rng.unit() * 0.5 + 0.5) * 6.0) as usize % 6;
        let f = 1.0 + 0.25 * rng.unit();
        match which {
            0 => q.fw = (q.fw * f).clamp(1.0, 64.0),
            1 => q.n1 = (q.n1 * f).round().clamp(1.0, 40.0),
            2 => q.dw = (q.dw * f).clamp(1.0, 80.0),
            3 => q.rb = (q.rb * f).clamp(0.2, 60.0),
            4 => q.n2 = (q.n2 * f).round().clamp(2.0, 30.0),
            _ => q.lb = (q.lb * f).clamp(1.0, 100.0),
        }
        let sq = score(&q, d);
        if sq > s {
            p = q;
            s = sq;
            println!("it {it}: score {s:.2}  fw {:.2} n1 {} n2 {} dw {:.2} rb {:.2} lb {:.1}", p.fw, p.n1, p.n2, p.dw, p.rb, p.lb);
        }
    }
    p
}

pub fn run() {
    let args: Vec<String> = std::env::args().skip(3).collect();
    let mut p = START;
    let mut dname = "ge".to_string();
    let mut w = 1.0;
    let mut seed = 0u64;
    for a in &args {
        if let Some((k, v)) = a.split_once('=') {
            match k {
                "diode" => dname = v.to_string(),
                "w" => w = v.parse().unwrap(),
                "seed" => seed = v.parse().unwrap(),
                _ => set(&mut p, k, v.parse().unwrap()),
            }
        }
    }
    if args.iter().any(|a| a == "input") {
        input_report(&args);
        return;
    }
    let d = dio(&dname);
    if args.iter().any(|a| a == "search") {
        let q = search(&p, d, 200, 7 + seed);
        println!("best: {:?}", q);
        let (n1, w1) = builds(&q, d, 24, 1.0);
        let (n15, _) = builds(&q, d, 24, 1.5);
        let (n2, _) = builds(&q, d, 24, 2.0);
        println!("builds passing: x1 {n1}/24 (worst margin {w1:.3}), x1.5 {n15}/24, x2 {n2}/24");
        return;
    }
    if args.iter().any(|a| a == "trace") {
        let r = cycle(&p, d, seed, w, true);
        println!("{r:?}");
        return;
    }
    let r = cycle(&p, d, seed, w, false);
    println!("{:?} margin {:.3}", r, r.margin());
    let (n, wm) = builds(&p, d, 24, w);
    println!("{n}/24 random builds pass at spread x{w} (worst margin {wm:.3})");
}

/// Input side of the word core: W is an inhibit gate, AND(x, y) = x and not (not y), driven by two standard
/// cores (x on a 6-turn winding, not-y on an 8-turn inhibit winding) read by the clock. W has flux fw.
pub fn input_cycle(fd: f64, fw: f64, nin: f64, ninh: f64, r: f64, l: f64, drv: f64, d: Diode, seed: u64, w: f64, x: bool, ny: bool) -> f64 {
    let mut rng = Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1);
    let mut u = |s: f64| if seed == 0 { 0.0 } else { w * s * rng.unit() };
    let mut mk = |flux: f64| Core { flux: flux * (1.0 + u(BOOK[0])), threshold: MID[1] * (1.0 + u(BOOK[1])), gs: MID[2] * (1.0 + u(BOOK[2])), squareness: 0.9 };
    let cores = vec![mk(MID[0] * fd), mk(MID[0] * fd), mk(MID[0] * fw)];
    let loops = vec![vec![(0usize, 31.0), (2usize, nin)], vec![(1usize, 31.0), (2usize, -ninh)]];
    let mut net = Net::new(cores, loops, d, 1.0, r, l);
    net.r[0] = r * (1.0 + u(0.2));
    net.r[1] = r * (1.0 + u(0.2));
    if x { net.phi[0] = net.cores[0].flux; }
    if ny { net.phi[1] = net.cores[1].flux; }
    let dv = drv * (1.0 + u(0.111));
    let mut drive = vec![0.0; 3];
    for k in 0..((12.0 + 8.0) / DT) as usize {
        let t = (k as f64 + 0.5) * DT;
        drive[0] = dv * pulse(t, 12.0);
        drive[1] = dv * pulse(t, 12.0);
        net.step(&drive, DT);
    }
    net.phi[2] / net.cores[2].flux
}

pub fn input_report(args: &[String]) {
    let (mut fd, mut fw, mut nin, mut ninh, mut r, mut l, mut drv) = (1.0, 3.41, 6.0, 8.0, 1.5, 60.0, 3.2);
    let mut dn = "ge".to_string();
    for a in args {
        if let Some((k, v)) = a.split_once('=') {
            match k {
                "fw" => fw = v.parse().unwrap(),
                "fd" => fd = v.parse().unwrap(),
                "nin" => nin = v.parse().unwrap(),
                "ninh" => ninh = v.parse().unwrap(),
                "r" => r = v.parse().unwrap(),
                "l" => l = v.parse().unwrap(),
                "drv" => drv = v.parse().unwrap(),
                "diode" => dn = v.to_string(),
                _ => {}
            }
        }
    }
    let d = dio(&dn);
    println!("word core W as an inhibit gate: driver flux {fd}, fw {fw}, input {nin} turns, inhibit {ninh} turns, loop {r} ohm {l} uH, clock {drv} At");
    for (name, x, ny, want_one) in [("x=1, not y=0 (selected)", true, false, true), ("x=0, not y=0", false, false, false), ("x=1, not y=1 (inhibited)", true, true, false), ("x=0, not y=1", false, true, false)] {
        let nom = input_cycle(fd, fw, nin, ninh, r, l, drv, d, 0, 1.0, x, ny);
        let (mut worst, mut ok) = (if want_one { 1.0f64 } else { 0.0 }, 0);
        for s in 1..=24 {
            let f = input_cycle(fd, fw, nin, ninh, r, l, drv, d, s, 1.0, x, ny);
            if want_one { worst = worst.min(f); if f >= 0.95 { ok += 1 } } else { worst = worst.max(f); if f <= 0.05 { ok += 1 } }
        }
        println!("  {name:<28} W flux nominal {nom:.3}, worst of 24 builds {worst:.3}, {ok}/24 pass");
    }
}
