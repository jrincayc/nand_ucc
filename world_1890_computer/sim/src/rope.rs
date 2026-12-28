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
    pub s0_pre: f64,   // restore run: smallest S0 flux fraction just before S0 is read
    pub s0_post: f64,  // largest S0 flux fraction after the S0 read pulse
    pub r_end: f64,    // R flux fraction at the very end (restored: >= 0.95)
    pub s0_end: f64,   // largest S0 flux fraction at the end (must stay ZERO)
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
    // RESTORE=1: after the select pulse, S0 is read (reset) at REST_TB, then a set pulse on R at REST_TC (all times us)
    let ev = |k: &str, d: f64| std::env::var(k).ok().and_then(|v| v.parse::<f64>().ok()).unwrap_or(d);
    let restore = std::env::var("RESTORE").is_ok();
    let (tb, tbw, ds, tc, tcw, dset) = (ev("REST_TB", 28.0), ev("REST_TBW", 3.0), ev("REST_DS", 0.25), ev("REST_TC", 56.0), ev("REST_TCW", 3.0), ev("REST_DSET", 0.6));
    let ttot = if restore { tc + tcw + 30.0 } else { p.tr + 10.0 };
    // ROPE_WAVE=file of "t mmf" lines (seltrans MX_DUMP): the select mmf from the line-driver model replaces the ideal pulse
    let wave: Option<Vec<(f64, f64)>> = std::env::var("ROPE_WAVE").ok().map(|f| std::fs::read_to_string(f).unwrap().lines().filter_map(|l| { let mut it = l.split_whitespace(); Some((it.next()?.parse().ok()?, it.next()?.parse().ok()?)) }).collect());
    let wave_at = |t: f64| -> f64 { match &wave { None => 0.0, Some(w) => { if t <= w[0].0 { return w[0].1; } for i in 1..w.len() { if t <= w[i].0 { let f = (t - w[i - 1].0) / (w[i].0 - w[i - 1].0); return w[i - 1].1 + f * (w[i].1 - w[i - 1].1); } } 0.0 } } };
    let wscale = ev("ROPE_WSCALE", 1.0);
    let (mut s0_pre, mut s0_post, mut s0_end) = (1.0f64, 0.0f64, 0.0f64);
    for st in 0..(ttot / DT) as usize {
        let t = (st as f64 + 0.5) * DT;
        if restore {
            for b in 0..k { drive[1 + b] = if t >= tb && t <= tb + tbw { ds } else { 0.0 }; }
            if t >= tc && t <= tc + tcw { drive[0] = -dset; }
            if st as f64 * DT <= tb && (st as f64 + 1.0) * DT > tb { for b in 0..k { s0_pre = s0_pre.min(net.phi[1 + b] / net.cores[1 + b].flux); } }
            if st as f64 * DT <= tb + tbw + 2.0 && (st as f64 + 1.0) * DT > tb + tbw + 2.0 { for b in 0..k { s0_post = s0_post.max(net.phi[1 + b] / net.cores[1 + b].flux); } }
        }
        if !(restore && t >= tc && t <= tc + tcw) { drive[0] = if sel.is_some() { 0.0 } else if wave.is_some() { wscale * wave_at(t) } else { dw * pulse(t, p.tr) }; }
        if let Some((_, _, v)) = sel { net.emf[k] = v * pulse(t, p.tr); }
        net.step(&drive, DT);
        for b in 0..k {
            ipk = ipk.max(net.i[b].abs());
        }
        if sel.is_some() { sipk = sipk.max(net.i[k]); }
    }
    for b in 0..k { s0_end = s0_end.max(net.phi[1 + b] / net.cores[1 + b].flux); }
    let mut r = R { s0_pre, s0_post, r_end: net.phi[0] / net.cores[0].flux, s0_end, s0: 1.0, left: net.phi[0] / net.cores[0].flux, dist: 0.0, ipk: if sel.is_some() { sipk } else { ipk } };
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
    if args.iter().any(|a| a == "restore") {
        std::env::set_var("RESTORE", "1");
        let ns = arg("n", 24.0) as u64;
        for &uone in &[false, true] {
            p.u_one = uone;
            let mut ok = 0;
            let (mut w_pre, mut w_post, mut w_rend, mut w_s0end, mut w_dist) = (1.0f64, 0.0f64, 1.0f64, 0.0f64, 0.0f64);
            for sd in 1..=ns {
                let r = cycle(&p, sd, wspread);
                let good = r.s0_pre >= 0.95 && r.s0_post <= 0.05 && r.r_end >= 0.95 && r.s0_end <= 0.05 && r.dist < 0.05;
                if good { ok += 1; }
                w_pre = w_pre.min(r.s0_pre); w_post = w_post.max(r.s0_post); w_rend = w_rend.min(r.r_end); w_s0end = w_s0end.max(r.s0_end); w_dist = w_dist.max(r.dist);
            }
            println!("restore k={} nu={} uone={} tb={:?} ds={:?} tc={:?} dset={:?} spread x{}: {ok}/{ns} pass; worst S0 before read {:.3}, S0 after read {:.3}, R at end {:.3}, S0 at end {:.3}, disturb {:.3}", p.k, p.nu, uone, std::env::var("REST_TB").ok(), std::env::var("REST_DS").ok(), std::env::var("REST_TC").ok(), std::env::var("REST_DSET").ok(), wspread, w_pre, w_post, w_rend, w_s0end, w_dist);
        }
        return;
    }
    let r = cycle(&p, args.iter().find_map(|a| a.strip_prefix("seed=").and_then(|v| v.parse().ok())).unwrap_or(0), wspread);
    println!("{r:?} margin {:.3}", r.margin());
}
