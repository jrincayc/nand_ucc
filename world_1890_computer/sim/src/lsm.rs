//! Word-organised (linear-select) metal-core memory: one word cycle.
//! A select core S (switching ZERO->ONE on read, ONE->ZERO on write) drives a word loop of ns2 turns
//! through the NB memory cores of its word (nw turns each). Each bit has a sense loop (nb turns)
//! through the selected core and through the unselected cores of its bit plane, represented by
//! two cores of multiplicity u/2 (one stored ONE, one stored ZERO). Information current on write
//! is a prescribed ampere-turn drive of +-fb on the memory cores and on the unselected cores
//! (method 2 of book section 24.1: word write mmf 2/3 Is, information +-1/3 Is).
//! Drivers of S are ideal current sources (ampere-turns, row/column anticoincidence not modelled).
use super::cuox::Diode;
use super::net::{Core, Net};
use super::sense;
use super::{BOOK, MID};

const DT: f64 = 0.02;
pub const NB: usize = 8;

#[derive(Clone, Copy, Debug)]
pub struct P {
    pub sm: f64,      // memory core scale: flux s^2, F0 s, Gs s
    pub nw: f64,      // word turns through each memory core
    pub ns2: f64,     // select core secondary turns
    pub fr: f64,      // select core flux / (NB*nw/ns2 * memory flux)
    pub d_read: f64,  // read drive on S, At
    pub d_write: f64, // write drive on S, At
    pub fb: f64,      // information mmf on memory cores, At
    pub rw: f64,      // word loop resistance (swamp + wire), ohm
    pub lw: f64,      // word loop inductance, uH
    pub nb: f64,      // sense turns
    pub rs: f64,      // sense loop resistance (load + wire), ohm
    pub ls: f64,      // sense loop inductance besides the cores, uH
    pub u: f64,       // other words in the plane
    pub sq: f64,      // squareness
    pub tr: f64,      // pulse length, us
    pub gm: f64,      // switching constant multiplier (slower tape)
    pub td: f64,      // tolerance of the drive currents (default: the book's 11.1 %)
}

pub const START: P = P { sm: 1.0, nw: 1.0, ns2: 8.0, fr: 3.2, d_read: 5.0, d_write: 2.5, fb: 0.15, rw: 3.5, lw: 1.0, nb: 1.0, rs: 2.0, ls: 1.0, u: 255.0, sq: 0.9, tr: 12.0, gm: 1.0, td: 0.111 };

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

#[derive(Clone, Debug, Default)]
pub struct R {
    pub one_v: f64,        // smallest read emf peak of a stored ONE (V)
    pub zero_v: f64,       // largest read emf peak of a stored ZERO (V)
    pub left: f64,         // largest flux fraction left in a core after read
    pub w_one: f64,        // smallest final flux fraction of a core written ONE
    pub w_zero: f64,       // largest final flux fraction of a core written ZERO
    pub u_one: f64,        // smallest flux fraction of an unselected ONE core at the end
    pub u_zero: f64,       // largest flux fraction of an unselected ZERO core
    pub dist: f64,         // largest disturbing mmf / threshold on an unselected core
    pub s_end: f64,        // flux fraction left in the select core at the end (must be ZERO)
    pub s_mid: f64,        // smallest select core flux fraction at the end of the read (must be ONE)
    pub iw_read: f64,      // peak word current in read (A)
    pub iw_write: (f64, f64), // word current at 1/2 of the write pulse: (min, max) over bits patterns
    pub wave: Vec<(f64, f64)>, // (t, emf) of bit 0 in the read
    pub keep: f64,         // anticoincidence cases: largest change of a stored memory core (flux fraction)
}

impl R {
    /// negative: some core is not fully switched or is disturbed (value = worst flux fraction - 0.95);
    /// positive: 1 - (largest disturbing mmf / threshold) on unselected cores
    pub fn margin(&self) -> f64 {
        let a = self.w_one.min(1.0 - self.w_zero).min(self.u_one).min(1.0 - self.u_zero).min(1.0 - self.left).min(1.0 - self.s_end).min(self.s_mid);
        if a < 0.95 {
            a - 0.95
        } else {
            1.0 - self.dist
        }
    }
}

fn pulse(t: f64, t0: f64, len: f64) -> f64 {
    let x = t - t0;
    if x < 0.0 || x > len {
        0.0
    } else {
        (x / 1.0).min(1.0).min(((len - x) / 1.0).max(0.0))
    }
}

/// Run one read-then-write cycle on a word storing `stored`, writing `newd`.
/// Select-current waveform from `sdloop chain seltrans` (MX_DUMP): total mmf of the drive winding, t from the select edge.
/// LSM_WAVE=file switches drive[0] to dw (the DC bias, resets S) minus that mmf; LSM_TW = start of the write window.
fn wave() -> Option<&'static Vec<(f64, f64)>> {
    static W: std::sync::OnceLock<Option<Vec<(f64, f64)>>> = std::sync::OnceLock::new();
    W.get_or_init(|| {
        let f = std::env::var("LSM_WAVE").ok()?;
        let t = std::fs::read_to_string(f).ok()?;
        Some(t.lines().filter_map(|l| { let mut i = l.split_whitespace(); Some((i.next()?.parse().ok()?, i.next()?.parse().ok()?)) }).collect())
    }).as_ref()
}
fn wave_at(w: &Vec<(f64, f64)>, t: f64) -> f64 {
    match w.iter().position(|&(a, _)| a >= t) {
        None => 0.0,
        Some(0) => w[0].1,
        Some(i) => { let (a0, b0) = w[i - 1]; let (a1, b1) = w[i]; b0 + (b1 - b0) * (t - a0) / (a1 - a0) }
    }
}

pub fn cycle(p: &P, seed: u64, w: f64, stored: u8, newd: u8, verbose: bool) -> R {
    // write window starts 4 us after the read pulse ends; the run ends 6 us after the write pulse
    let wv = wave();
    let anti: Option<(char, f64, f64)> = std::env::var("LSM_ANTI").ok().map(|s| { let v: Vec<&str> = s.split(',').collect(); (v[0].chars().next().unwrap(), v.get(1).map_or(0.0, |x| x.parse().unwrap()), v.get(2).map_or(0.0, |x| x.parse().unwrap())) });
    let envf = |k: &str, d: f64| std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d);
    let tw = if wv.is_some() { envf("LSM_TW", 28.0) } else { p.tr + 4.0 };
    let tend = if wv.is_some() { tw + p.tr + 8.0 } else { 2.0 * p.tr + 10.0 };
    let mut rng = Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1);
    let mut u = |x: f64| if seed == 0 { 0.0 } else { w * x * rng.unit() };
    let sm = p.sm;
    let mut mk = |flux: f64, f0: f64, gs: f64| Core { flux: flux * (1.0 + u(BOOK[0])), threshold: f0 * (1.0 + u(BOOK[1])), gs: gs * (1.0 + u(BOOK[2])), squareness: p.sq };
    let phim = MID[0] * sm * sm;
    let phis = p.fr * NB as f64 * p.nw / p.ns2 * phim;
    let mut cores = vec![mk(phis, MID[1], MID[2] * p.gm)];
    for _ in 0..(3 * NB) {
        cores.push(mk(phim, MID[1] * sm, MID[2] * sm * p.gm));
    }
    let nc = cores.len();
    let m = |b: usize| 1 + b;
    let u1 = |b: usize| 1 + NB + b;
    let u0 = |b: usize| 1 + 2 * NB + b;
    let mut loops = vec![{
        let mut v = vec![(0usize, p.ns2)];
        for b in 0..NB {
            v.push((m(b), p.nw));
        }
        v
    }];
    for b in 0..NB {
        loops.push(vec![(m(b), p.nb), (u1(b), p.nb), (u0(b), p.nb)]);
    }
    let mut net = Net::new(cores, loops, Diode::Short, 1.0, p.rw, p.lw);
    net.r[0] = p.rw * (1.0 + u(0.2));
    for b in 0..NB {
        net.r[1 + b] = p.rs * (1.0 + u(0.2));
        net.l[1 + b] = p.ls;
        net.mult[u1(b)] = 0.5 * p.u;
        net.mult[u0(b)] = 0.5 * p.u;
        net.phi[m(b)] = if (stored >> b) & 1 == 1 { net.cores[m(b)].flux } else { 0.0 };
        net.phi[u1(b)] = net.cores[u1(b)].flux;
    }
    let dr = p.d_read * (1.0 + u(p.td));
    let dw = p.d_write * (1.0 + u(p.td));
    let fb: Vec<f64> = (0..NB).map(|_| p.fb * (1.0 + u(p.td))).collect();
    let mut r = R { s_mid: 1.0, one_v: f64::INFINITY, zero_v: 0.0, u_one: 1.0, u_zero: 0.0, w_one: 1.0, ..Default::default() };
    let mut drive = vec![0.0; nc];
    let mut prev: Vec<f64> = (0..nc).map(|c| net.phi[c] + net.psi[c]).collect();
    let mut peak = [0.0f64; NB];
    let mut iw_mid = Vec::new();
    let nrep = std::env::var("LSM_REP").ok().and_then(|v| v.parse::<f64>().ok()).unwrap_or(1.0);
    let steps = (nrep * tend / DT) as usize;
    for k in 0..steps {
        let t0_ = (k as f64 + 0.5) * DT;
        let t = if anti.is_some() { t0_ % tend } else { t0_ };
        if let Some((cs, e, sk)) = anti {
            // anticoincidence: row current Is (toward ONE), column current Is (toward ZERO) on every select core
            // b: same row, other column: row Is, column Is(1-e) delayed by sk; c: other row, other column: column only; d: other row, selected column: write column pulse only
            let rd_ = pulse(t, 0.0, p.tr);
            drive[0] = match cs {
                'b' => -dr * (rd_ - (1.0 - e) * pulse(t, sk, p.tr)),
                'c' => dr * (1.0 - e) * pulse(t, sk, p.tr),
                'd' => dw * pulse(t, tw, p.tr),
                // with the DC bias winding (dw, toward ZERO) always on; row mmf = dr + dw
                'B' => dw - (dr + dw) * rd_ + (dr + dw) * (1.0 - e) * pulse(t, sk, p.tr),
                'C' => dw + (dr + dw) * (1.0 - e) * pulse(t, sk, p.tr),
                'D' => dw,
                _ => -dr * rd_ + dw * pulse(t, tw, p.tr),
            };
        } else
        { drive[0] = match wv { Some(wf) => dw - wave_at(wf, t) * (1.0 + u(p.td)), None => -dr * pulse(t, 0.0, p.tr) + dw * pulse(t, tw, p.tr) }; }
        let pi = pulse(t, tw - 0.5, p.tr + 1.0);
        for b in 0..NB {
            let d = if (newd >> b) & 1 == 1 { -fb[b] } else { fb[b] } * pi;
            drive[m(b)] = d;
            drive[u1(b)] = d;
            drive[u0(b)] = d;
        }
        net.step(&drive, DT);
        // open-circuit sense emf of the selected core, read phase
        for b in 0..NB {
            let c = m(b);
            let now = net.phi[c] + net.psi[c];
            let e = -p.nb * (now - prev[c]) / DT;
            if t < tw {
                peak[b] = peak[b].max(e);
                if b == 0 {
                    r.wave.push((t, e));
                }
            }
        }
        for c in 0..nc {
            prev[c] = net.phi[c] + net.psi[c];
        }
        if t < tw {
            r.iw_read = r.iw_read.max(net.i[0].abs());
        }
        if (t - (tw + 0.5 * p.tr)).abs() < 0.5 * DT {
            iw_mid.push(net.i[0]);
        }
        // disturb on unselected cores
        for b in 0..NB {
            let i = net.i[1 + b];
            let (c1, c0) = (u1(b), u0(b));
            let f1 = p.nb * i - drive[c1];
            let f0 = p.nb * i - drive[c0];
            r.dist = r.dist.max((-f1 / net.cores[c1].threshold).max(f0 / net.cores[c0].threshold));
        }
        if (t - (tw - 1.0)).abs() < 0.5 * DT {
            r.s_mid = net.phi[0] / net.cores[0].flux;
            for b in 0..NB {
                r.left = r.left.max(net.phi[m(b)] / net.cores[m(b)].flux);
            }
        }
        if verbose && k % 25 == 0 {
            println!("t={t:5.2} S={:.3} iw={:+.3} A  M0={:.3} M1={:.3}  i_s0={:+.3} A", net.phi[0] / net.cores[0].flux, net.i[0], net.phi[1] / net.cores[1].flux, net.phi[2] / net.cores[2].flux, net.i[1]);
        }
    }
    r.s_end = net.phi[0] / net.cores[0].flux;
    for b in 0..NB {
        let sb = if (stored >> b) & 1 == 1 { 1.0 } else { 0.0 };
        r.keep = r.keep.max((net.phi[m(b)] / net.cores[m(b)].flux - sb).abs());
    }
    for b in 0..NB {
        let f = net.phi[m(b)] / net.cores[m(b)].flux;
        if (stored >> b) & 1 == 1 {
            r.one_v = r.one_v.min(peak[b]);
        } else {
            r.zero_v = r.zero_v.max(peak[b]);
        }
        if (newd >> b) & 1 == 1 {
            r.w_one = r.w_one.min(f);
        } else {
            r.w_zero = r.w_zero.max(f);
        }
        r.u_one = r.u_one.min(net.phi[u1(b)] / net.cores[u1(b)].flux);
        r.u_zero = r.u_zero.max(net.phi[u0(b)] / net.cores[u0(b)].flux);
    }
    if let (Some(a), Some(b)) = (iw_mid.iter().cloned().reduce(f64::min), iw_mid.iter().cloned().reduce(f64::max)) {
        r.iw_write = (a, b);
    }
    r
}

pub const WORDS: [(u8, u8); 6] = [(0xFF, 0x00), (0x00, 0xFF), (0xAA, 0x55), (0x55, 0xAA), (0xFF, 0xFF), (0x00, 0x00)];

/// Worst result over the test words for one build.
pub fn worst(p: &P, seed: u64, w: f64) -> R {
    let mut o = R { s_mid: 1.0, one_v: f64::INFINITY, u_one: 1.0, w_one: 1.0, iw_write: (f64::INFINITY, f64::NEG_INFINITY), ..Default::default() };
    for &(s, n) in WORDS.iter() {
        let r = cycle(p, seed, w, s, n, false);
        o.one_v = o.one_v.min(r.one_v);
        o.zero_v = o.zero_v.max(r.zero_v);
        o.left = o.left.max(r.left);
        o.w_one = o.w_one.min(r.w_one);
        o.w_zero = o.w_zero.max(r.w_zero);
        o.u_one = o.u_one.min(r.u_one);
        o.u_zero = o.u_zero.max(r.u_zero);
        o.dist = o.dist.max(r.dist);
        o.s_end = o.s_end.max(r.s_end);
        o.s_mid = o.s_mid.min(r.s_mid);
        o.keep = o.keep.max(r.keep);
        o.iw_read = o.iw_read.max(r.iw_read);
        o.iw_write = (o.iw_write.0.min(r.iw_write.0), o.iw_write.1.max(r.iw_write.1));
    }
    o
}

pub fn show(p: &P, seeds: u64, w: f64) {
    let n0 = worst(p, 0, 1.0);
    println!("nominal: ONE emf {:.3} V, ZERO emf {:.3} V, left {:.3}, write ONE {:.3} ZERO {:.3}, unsel ONE {:.3} ZERO {:.3}, disturb {:.2}, iw read {:.3} A, iw write {:.3}..{:.3} A, margin {:.2}", n0.one_v, n0.zero_v, n0.left, n0.w_one, n0.w_zero, n0.u_one, n0.u_zero, n0.dist, n0.iw_read, n0.iw_write.0, n0.iw_write.1, n0.margin());
    let mut ok = 0;
    let (mut m, mut v1, mut v0) = (f64::INFINITY, f64::INFINITY, 0.0f64);
    for s in 1..=seeds {
        let r = worst(p, s, w);
        if r.margin() > 0.0 {
            ok += 1;
        } else {
            println!("  seed {s} fails: margin {:.2} s_mid {:.3} s_end {:.3} left {:.3} w_one {:.3} w_zero {:.3} u_one {:.3} u_zero {:.3}", r.margin(), r.s_mid, r.s_end, r.left, r.w_one, r.w_zero, r.u_one, r.u_zero);
        }
        m = m.min(r.margin());
        v1 = v1.min(r.one_v);
        v0 = v0.max(r.zero_v);
    }
    println!("spreads x{w}: {ok}/{seeds} builds pass, worst margin {m:.2}, smallest ONE emf {v1:.3} V, largest ZERO emf {v0:.3} V");
}

fn set(p: &mut P, k: &str, v: f64) -> bool {
    match k {
        "sm" => p.sm = v,
        "nw" => p.nw = v,
        "ns2" => p.ns2 = v,
        "fr" => p.fr = v,
        "dr" => p.d_read = v,
        "dw" => p.d_write = v,
        "fb" => p.fb = v,
        "rw" => p.rw = v,
        "lw" => p.lw = v,
        "nb" => p.nb = v,
        "rs" => p.rs = v,
        "ls" => p.ls = v,
        "u" => p.u = v,
        "sq" => p.sq = v,
        "tr" => p.tr = v,
        "td" => p.td = v,
        "gm" => p.gm = v,
        _ => return false,
    }
    true
}

/// One-at-a-time scan: each parameter times a set of factors, worst margin over `n` builds.
fn scan(p: &P, w: f64, n: u64) {
    println!("worst margin over {n} builds at spreads x{w} (negative: failure), parameter x factor");
    let fac = [0.5, 0.7, 0.85, 1.0, 1.15, 1.3, 1.5, 2.0];
    print!("{:>6}", "");
    for f in fac {
        print!(" {f:>6.2}");
    }
    println!();
    for k in ["dr", "dw", "fb", "rw", "fr", "tr", "rs", "nb", "u"] {
        let mut v0 = P { ..*p };
        let base = match k { "dr" => p.d_read, "dw" => p.d_write, "fb" => p.fb, "rw" => p.rw, "fr" => p.fr, "tr" => p.tr, "rs" => p.rs, "nb" => p.nb, _ => p.u };
        print!("{k:>6}");
        for f in fac {
            set(&mut v0, k, base * f);
            let m = (0..=n).map(|s| worst(&v0, s, if s == 0 { 1.0 } else { w }).margin()).fold(f64::INFINITY, f64::min);
            print!(" {m:>6.2}");
        }
        println!("   (nominal {base})");
    }
}

/// Feed the read emf of bit 0 (stored ONE, and stored ZERO) into the sense chain.
fn chain_feed(p: &P) {
    let chain = |rs: f64, ls: f64| sense::P { s: [0.16920565733501663, 0.6215397584109723, 0.8531867745194515], ns: 4.0, out: [80.0, 80.0, 63.0], inn: [17.0, 10.0, 4.0], fd: [6.5, 6.5, 6.5], rs, ls, l: 0.5 };
    // line inductance: 1 uH of wire plus the unselected cores (about 0.016 uH each per turn^2)
    let ls = 1.0 + 0.016 * p.u * p.nb * p.nb;
    println!("sense line inductance {ls:.1} uH; chain output flux fraction (ONE should be >= 0.9, ZERO <= 0.1)");
    println!("{:<8} {:>5}  {:>14}  {:>14}  {:>14}", "diode", "rs", "nominal ONE/ZERO", "10 builds: min ONE", "max ZERO");
    for d in ["ge", "cu0.2", "cu1", "cu3"] {
        let dd = sense::dio(d);
        for rs in [0.7, 2.0, 5.0] {
            let cp = chain(rs, ls);
            let mut out = Vec::new();
            for (sd, (st, nd)) in [(0u64, (0xFFu8, 0x00u8)), (0, (0x00, 0xFF))] {
                let r = cycle(p, sd, 1.0, st, nd, false);
                let wave = r.wave.clone();
                let f = move |t: f64| wave.get((t / DT) as usize).map(|x| x.1).unwrap_or(0.0);
                out.push(sense::run_wave(&cp, dd, 0, &f, false).0[4]);
            }
            let (mut mn, mut mx) = (f64::INFINITY, 0.0f64);
            for sd in 1..=10u64 {
                let (a, b) = (cycle(p, sd, 1.0, 0xFF, 0x00, false), cycle(p, sd, 1.0, 0x00, 0x00, false));
                let (wa, wb) = (a.wave.clone(), b.wave.clone());
                let fa = move |t: f64| wa.get((t / DT) as usize).map(|x| x.1).unwrap_or(0.0);
                let fb = move |t: f64| wb.get((t / DT) as usize).map(|x| x.1).unwrap_or(0.0);
                mn = mn.min(sense::run_wave(&cp, dd, sd, &fa, false).0[4]);
                mx = mx.max(sense::run_wave(&cp, dd, sd, &fb, false).0[4]);
            }
            println!("{d:<8} {rs:>5.1}  {:>6.3} / {:>6.3}  {:>14.3}  {:>14.3}", out[0], out[1], mn, mx);
        }
    }
}

/// Do the copper-oxide chain designs found for the plane work with the larger LSM signal?
fn cu_chain() {
    let ps = [
        ("cu0.2", sense::P { s: [0.14545027071131114, 0.18621386072743235, 0.16790290772443467], ns: 10.0, out: [79.0, 39.0, 65.0], inn: [11.0, 17.0, 9.0], fd: [6.470276148656083, 3.1968748329784074, 6.5], rs: 2.0, ls: 3.0, l: 0.5127959341371432 }),
        ("cu1", sense::P { s: [0.14064993037594017, 0.20845323495315912, 0.2849152402707952], ns: 3.0, out: [80.0, 40.0, 6.0], inn: [14.0, 8.0, 12.0], fd: [6.167594461718488, 6.5, 6.5], rs: 0.7, ls: 1.0, l: 0.759125765136306 }),
        ("cu3", sense::P { s: [0.14119395209597752, 0.2080042110485074, 0.2716721024947683], ns: 5.0, out: [80.0, 38.0, 8.0], inn: [17.0, 8.0, 27.0], fd: [5.314043592856165, 6.5, 6.5], rs: 0.7, ls: 1.0, l: 0.6852996898024697 }),
    ];
    println!("copper-oxide chain output flux fraction for a 2 us half-sine input of the given peak (V)");
    for (n, p) in ps {
        print!("{n:<6}");
        for v in [0.073, 0.1, 0.15, 0.2, 0.3, 0.4] {
            print!("  {v:.3}V: {:.3}", sense::run(&p, sense::dio(n), 0, v));
        }
        println!();
    }
}

/// Random local search over the drive and swamp parameters for a given tape (gm), at book spreads.
fn search(p0: &P, iters: usize, seed: u64) {
    let mut rng = Rng(seed | 1);
    let score = |q: &P| -> f64 {
        let mut m = f64::INFINITY;
        for s in 0..=6u64 {
            m = m.min(worst(q, s, 1.0).margin());
        }
        m
    };
    let mut best = *p0;
    let mut bs = score(&best);
    println!("start score {bs:.3}");
    for it in 0..iters {
        let mut q = best;
        let k = 1 + (rng.unit().abs() * 3.0) as usize;
        for _ in 0..k {
            let f = 1.0 + 0.12 * rng.unit();
            match (rng.unit().abs() * 6.0) as usize {
                0 => q.rw *= f,
                1 => q.fr *= f,
                2 => q.d_read *= f,
                3 => q.d_write *= f,
                4 => q.fb *= f,
                _ => q.tr *= f,
            }
        }
        let sc = score(&q);
        if sc > bs {
            bs = sc;
            best = q;
            println!("it {it}: score {bs:.3} rw {:.2} fr {:.2} dr {:.2} dw {:.2} fb {:.3} tr {:.1}", q.rw, q.fr, q.d_read, q.d_write, q.fb, q.tr);
        }
    }
}

pub fn run() {
    let args: Vec<String> = std::env::args().skip(3).collect();
    let mut p = START;
    let mut wsp = 1.0;
    let mut seed = 0u64;
    let (mut st, mut nd) = (0xAAu8, 0x55u8);
    for a in &args {
        if let Some((k, v)) = a.split_once('=') {
            let v: f64 = v.parse().unwrap();
            match k {
                "w" => wsp = v,
                "seed" => seed = v as u64,
                "stored" => st = v as u8,
                "newd" => nd = v as u8,
                _ => {
                    set(&mut p, k, v);
                }
            }
        }
    }
    if let (Ok(a), false) = (std::env::var("LSM_ANTI"), args.iter().any(|x| x == "words")) {
        let n = worst(&p, 0, 1.0);
        let mut k = n.keep; let mut sm = n.s_mid; let mut se = n.s_end;
        for s in 1..=12 { let r = worst(&p, s, wsp); k = k.max(r.keep); sm = sm.min(r.s_mid); se = se.max(r.s_end); }
        println!("anti {a}: keep nominal {:.3}, worst of 12 builds at x{wsp} {k:.3}; select core flux at end of read {sm:.3}, at end {se:.3}", n.keep);
        return;
    }
    if args.iter().any(|a| a == "words") {
        for &(a, b) in WORDS.iter() {
            let r = cycle(&p, seed, wsp, a, b, false);
            println!("{a:02x}->{b:02x}: keep {:.3} margin {:.2} s_mid {:.3} s_end {:.3} left {:.3} w_one {:.3} w_zero {:.3} dist {:.2} iw {:.3}..{:.3}", r.keep, r.margin(), r.s_mid, r.s_end, r.left, r.w_one, r.w_zero, r.dist, r.iw_write.0, r.iw_write.1);
        }
        return;
    }
    if args.iter().any(|a| a == "trace") {
        let r = cycle(&p, seed, wsp, st, nd, true);
        println!("{:?}", (r.one_v, r.zero_v, r.left, r.w_one, r.w_zero, r.u_one, r.u_zero, r.dist));
        return;
    }
    if args.iter().any(|a| a == "search") {
        search(&p, 160, 7 + seed);
        return;
    }
    if args.iter().any(|a| a == "cuchain") {
        cu_chain();
        return;
    }
    if args.iter().any(|a| a == "chain") {
        chain_feed(&p);
        return;
    }
    if args.iter().any(|a| a == "scan") {
        scan(&p, wsp, 12);
        return;
    }
    if args.iter().any(|a| a == "grid") {
        let w = wsp;
        println!("worst margin over 10 builds at spreads x{w}: rows dw, columns fb");
        let fbs = [0.12, 0.13, 0.14, 0.15, 0.16];
        print!("{:>6}", "");
        for f in fbs {
            print!(" {f:>6.2}");
        }
        println!();
        for k in 0..8 {
            let dw = 2.2 + 0.1 * k as f64;
            print!("{dw:>6.2}");
            for f in fbs {
                let q = P { d_write: dw, fb: f, ..p };
                let m = (1..=10).map(|s| worst(&q, s, w).margin()).fold(f64::INFINITY, f64::min);
                print!(" {m:>6.2}");
            }
            println!();
        }
        return;
    }
    show(&p, 12, wsp);
}
