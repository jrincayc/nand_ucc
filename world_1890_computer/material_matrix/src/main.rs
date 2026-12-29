//! Material matrix: rung 0 (Y = (A and not B) or C) and rung 1 (register bit) of the demo, simulated for every pair of
//! core material and diode type listed in params/cores.csv and params/diodes.csv. Dependency free.
//! The core/loop solver is the one of sim/src/net.rs (copied so that this crate stands alone), with a diode model that
//! takes its parameters from the CSV. Input cores are set directly (the write circuit is not part of the matrix).
//!
//! Usage: material_matrix [--cores F] [--diodes F] [--out DIR] [--only TEXT] [--check] [--list]
//! Env: MM_THREADS (2), MM_BUILDS (12 random builds per robust test), MM_QUICK=1 (small grid, for tests).
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;

const BOOK: [f64; 6] = [0.078, 0.048, 0.074, 0.111, 0.15, 0.43]; // flux, F0, Gs, drive, diode drop, R (book half-widths)
const R_LOOP: f64 = 1.75 * 1.6; // ohm, loop resistance of the demo (book mid x1.6)
const L_LOOP: f64 = 70.0; // uH
const RP: f64 = 47.0; // probe resistor, ohm
const BASE_PHASE: f64 = 14.0; // us

fn envf(k: &str, d: f64) -> f64 {
    std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d)
}

// ------------------------------------------------------------------ parameter tables
#[derive(Clone)]
struct CoreMat {
    name: String,
    bs: f64,
    f0_apm: f64,
    sw_wall: f64,
    sq: f64,
    rho: f64,
    thick: f64,
    flux0: f64,
    path_mm: f64,
    basis: String,
}

impl CoreMat {
    /// switching constant A/m*us: wall-limited floor or the eddy estimate Bs t^2/(8 rho), whichever is larger
    fn sw(&self) -> f64 {
        let eddy = if self.thick > 0.0 && self.rho > 0.0 { self.bs * (self.thick * 1e-6).powi(2) / (8.0 * self.rho * 1e-8) * 1e6 } else { 0.0 };
        self.sw_wall.max(eddy)
    }
    fn geo(&self, z: f64) -> Geo {
        let area = self.flux0 * 1e-6 / (2.0 * self.bs) * 1e6; // mm2 of the reference core
        let path0 = if self.path_mm > 0.0 { self.path_mm } else { 7.85 * area.sqrt() };
        let path = (path0 * z.sqrt()).max(16.0) * 1e-3; // m; 16 mm floor: the demo core size, the smallest ring that still holds the windings
        Geo { flux: self.flux0 * z, area_mm2: area * z, path_mm: path * 1e3, f0: self.f0_apm * path, gs: self.sw() * path, sq: self.sq }
    }
}

#[derive(Clone, Copy)]
struct Geo {
    flux: f64,
    area_mm2: f64,
    path_mm: f64,
    f0: f64, // At
    gs: f64, // At us
    sq: f64,
}

#[derive(Clone, Copy, PartialEq)]
enum Kind {
    Shockley,
    BookGe,
    Cuox,
    Ideal,
}

#[derive(Clone)]
struct DiodeSpec {
    name: String,
    kind: Kind,
    n: f64,
    is: f64,
    rs: f64,
    vk: f64,
    rscm: f64,
    area: f64,
    rrev: f64,
    cap: f64,
    rating: f64,
    basis: String,
}

/// One loop's diode stack: nd identical diodes in series.
#[derive(Clone)]
struct Dio {
    spec: Option<DiodeSpec>, // None: plain winding loop
    nd: f64,
}

fn book_ge(i: f64) -> f64 {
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

impl Dio {
    /// voltage across the stack for junction current x; kk = per-loop forward-drop spread factor
    fn volts(&self, x: f64, kk: f64) -> f64 {
        let s = match &self.spec {
            None => return 0.0,
            Some(s) => s,
        };
        if x <= 0.0 {
            return x * self.nd * if s.kind == Kind::Cuox { s.rrev / s.area } else { s.rrev };
        }
        let f = match s.kind {
            Kind::Shockley => s.n * 0.02585 * (1.0 + x / s.is).ln() + x * s.rs,
            Kind::BookGe => book_ge(x),
            Kind::Cuox => s.vk * (1.0 - (-x / (0.005 * s.area)).exp()) + x * s.rscm / s.area,
            Kind::Ideal => x * 0.001,
        };
        self.nd * kk * f
    }
    /// capacitance of the stack, uF
    fn farads(&self) -> f64 {
        match &self.spec {
            None => 0.0,
            Some(s) => (if s.kind == Kind::Cuox { s.cap * s.area } else { s.cap * 1e-6 }) / self.nd,
        }
    }
}

fn read_csv(path: &str) -> Vec<Vec<String>> {
    let text = std::fs::read_to_string(path).unwrap_or_else(|e| panic!("cannot read {path}: {e}"));
    let mut rows: Vec<Vec<String>> = vec![];
    let mut header = false;
    for line in text.lines() {
        let l = line.trim();
        if l.is_empty() || l.starts_with('#') {
            continue;
        }
        if !header {
            header = true;
            continue;
        }
        rows.push(l.split(',').map(|s| s.trim().to_string()).collect());
    }
    rows
}

fn num(s: &str) -> f64 {
    s.parse().unwrap_or_else(|_| panic!("bad number '{s}'"))
}

fn load_cores(path: &str) -> Vec<CoreMat> {
    read_csv(path)
        .into_iter()
        .map(|r| CoreMat { name: r[0].clone(), bs: num(&r[1]), f0_apm: num(&r[2]), sw_wall: num(&r[3]), sq: num(&r[4]), rho: num(&r[5]), thick: num(&r[6]), flux0: num(&r[7]), path_mm: num(&r[8]), basis: r[9..].join(";") })
        .collect()
}

fn load_diodes(path: &str) -> Vec<DiodeSpec> {
    read_csv(path)
        .into_iter()
        .map(|r| {
            let kind = match r[1].as_str() {
                "shockley" => Kind::Shockley,
                "bookge" => Kind::BookGe,
                "cuox" => Kind::Cuox,
                "ideal" => Kind::Ideal,
                k => panic!("unknown diode kind {k}"),
            };
            DiodeSpec { name: r[0].clone(), kind, n: num(&r[2]), is: num(&r[3]), rs: num(&r[4]), vk: num(&r[5]), rscm: num(&r[6]), area: num(&r[7]), rrev: num(&r[8]), cap: num(&r[9]), rating: num(&r[10]), basis: r[11..].join(";") }
        })
        .collect()
}

// ------------------------------------------------------------------ core and loop solver (sim/src/net.rs)
#[derive(Clone, Copy)]
struct Core {
    flux: f64,
    threshold: f64,
    gs: f64,
    squareness: f64,
}

impl Core {
    fn switched(&self, old: f64, f: f64, dt: f64) -> f64 {
        let over = if f > self.threshold {
            f - self.threshold
        } else if f < -self.threshold {
            f + self.threshold
        } else {
            0.0
        };
        (old + dt * self.flux * over / self.gs).clamp(0.0, self.flux)
    }
    fn reversible(&self, f: f64) -> f64 {
        let d = self.flux * (1.0 - self.squareness) / (1.0 + self.squareness);
        d * (f / (5.0 * self.threshold)).clamp(-1.0, 1.0)
    }
}

struct Net {
    cores: Vec<Core>,
    loops: Vec<Vec<(usize, f64)>>,
    diode: Vec<Dio>,
    k: Vec<f64>,
    r: Vec<f64>,
    l: Vec<f64>,
    phi: Vec<f64>,
    psi: Vec<f64>,
    i: Vec<f64>,
    v: Vec<f64>,
}

impl Net {
    fn step(&mut self, drive: &[f64], dt: f64) {
        let mut mmf: Vec<f64> = drive.iter().map(|d| -d).collect();
        for (m, w) in self.loops.iter().enumerate() {
            for &(c, n) in w {
                mmf[c] += n * self.i[m];
            }
        }
        let mut i = self.i.clone();
        let mut v = self.v.clone();
        for _sweep in 0..40 {
            let mut change: f64 = 0.0;
            for (m, w) in self.loops.iter().enumerate() {
                for &(c, n) in w {
                    mmf[c] -= n * i[m];
                }
                let diode = &self.diode[m];
                let cap = diode.farads();
                let residual = |x: f64| {
                    let vd = diode.volts(x, self.k[m]);
                    let cur = x + cap * (vd - self.v[m]) / dt;
                    let mut e = -vd - self.r[m] * cur - self.l[m] * (cur - self.i[m]) / dt;
                    for &(c, n) in w {
                        let core = &self.cores[c];
                        let f = mmf[c] + n * cur;
                        let new = core.switched(self.phi[c], f, dt) + core.reversible(f);
                        e -= n * (new - self.phi[c] - self.psi[c]) / dt;
                    }
                    (e, cur, vd)
                };
                let (mut lo, mut hi) = (-1.0, 2.0);
                for _ in 0..34 {
                    let x = 0.5 * (lo + hi);
                    if residual(x).0 > 0.0 {
                        lo = x;
                    } else {
                        hi = x;
                    }
                }
                let (_, cur, vd) = residual(lo);
                change = change.max((cur - i[m]).abs());
                i[m] = cur;
                v[m] = vd;
                for &(c, n) in w {
                    mmf[c] += n * cur;
                }
            }
            if change < 2e-4 {
                break;
            }
        }
        for c in 0..self.cores.len() {
            self.phi[c] = self.cores[c].switched(self.phi[c], mmf[c], dt);
            self.psi[c] = self.cores[c].reversible(mmf[c]);
        }
        self.i = i;
        self.v = v;
    }
}

// ------------------------------------------------------------------ random builds
#[derive(Clone, Copy, PartialEq)]
enum Mode {
    Slow,
    Fast,
    Random(u64),
}

struct Rng(u64);
impl Rng {
    fn u(&mut self) -> f64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        (self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11) as f64 / (1u64 << 52) as f64 - 1.0
    }
}

struct Pick {
    mode: Mode,
    rng: Rng,
}
impl Pick {
    fn new(mode: Mode) -> Pick {
        Pick { mode, rng: Rng(match mode { Mode::Random(s) => s.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1, _ => 1 }) }
    }
    /// slow corner value (+1 = the high side that makes the circuit slow); random builds draw uniformly in [-1, 1]
    fn p(&mut self, slow: f64) -> f64 {
        match self.mode {
            Mode::Slow => slow,
            Mode::Fast => -slow,
            Mode::Random(_) => self.rng.u(),
        }
    }
}

// ------------------------------------------------------------------ designs and circuits
#[derive(Clone, Copy)]
struct Design {
    z: f64,     // core size factor: flux x z, path x sqrt(z)
    s: f64,     // turns scale: N1 = 12 s, N2 = 2 s, Ni = 3 s; loop R and L x s^2
    nd: usize,  // diodes in series per loop
    m: f64,     // clock mmf in units of the nominal F0 of the core
    phase: f64, // us per clock phase
}

struct Rung {
    name: &'static str,
    ncore: usize,
    in_a: Vec<bool>,                          // core is on clock string A (read in the A phase)
    loops: Vec<Vec<(usize, f64)>>,            // (core, turns) with turns in units: 1 = N1 (sender), 2 = N2, -3 = inhibit
    tap: usize,                               // core read by the probe tap
}

fn rung0() -> Rung {
    // IA IB IC G1 D1 G2 Y
    Rung { name: "rung0", ncore: 7, in_a: vec![true, true, true, false, false, true, false], tap: 6, loops: vec![
        vec![(0, 1.0), (3, 2.0)], vec![(1, 1.0), (3, -3.0)], vec![(2, 1.0), (4, 2.0)], vec![(3, 1.0), (5, 2.0)], vec![(4, 1.0), (5, 2.0)], vec![(5, 1.0), (6, 2.0)] ] }
}

fn rung1() -> Rung {
    // LD D Q O R
    Rung { name: "rung1", ncore: 5, in_a: vec![true, true, true, false, false], tap: 2, loops: vec![
        vec![(0, 1.0), (3, 2.0), (4, 2.0)], vec![(1, 1.0), (4, -3.0)], vec![(2, 1.0), (3, 2.0)], vec![(3, 1.0), (2, 2.0)], vec![(4, 1.0), (2, -3.0)] ] }
}

struct Built {
    net: Net,
    amp: f64,
    rise: f64,
    nlogic: usize,
}

fn build(geo: &Geo, dio: &DiodeSpec, d: &Design, rung: &Rung, mode: Mode, w: f64) -> Built {
    let mut pk = Pick::new(mode);
    let mut cores = vec![];
    for _ in 0..rung.ncore {
        let flux = geo.flux * (1.0 + BOOK[0] * match mode { Mode::Random(_) => pk.p(0.0) * w, _ => 0.0 });
        let threshold = match mode {
            Mode::Slow => geo.f0 * (1.0 + BOOK[1]),
            Mode::Fast => geo.f0 * 0.15 / 0.21,
            Mode::Random(_) => geo.f0 * (0.185 + 0.035 * pk.p(0.0) * w) / 0.21,
        };
        let gs = geo.gs * (1.0 + BOOK[2] * pk.p(1.0) * if matches!(mode, Mode::Random(_)) { w } else { 1.0 });
        cores.push(Core { flux, threshold, gs, squareness: geo.sq });
    }
    let s2 = d.s * d.s;
    // MM_LRULE=1: loop L and R follow the core energy (L, R x (0.21 At / F0) x (flux / 4.608 uWb)); default: the demo's 70 uH and 2.8 ohm x s^2
    let kappa = if std::env::var("MM_LRULE").is_ok() { (0.21 / geo.f0) * (geo.flux / 4.608) } else { 1.0 };
    let (n1, n2, ni) = (12.0 * d.s, 2.0 * d.s, 3.0 * d.s);
    let mut loops: Vec<Vec<(usize, f64)>> = rung
        .loops
        .iter()
        .map(|l| l.iter().map(|&(c, t)| (c, if t == 1.0 { n1 } else if t == 2.0 { n2 } else { -ni })).collect())
        .collect();
    let nlogic = loops.len();
    loops.push(vec![(rung.tap, n1)]);
    let m = loops.len();
    let stack = Dio { spec: Some(dio.clone()), nd: d.nd as f64 };
    let (mut k, mut r, mut l) = (vec![], vec![], vec![]);
    let sc = |p: f64| if matches!(mode, Mode::Random(_)) { p * w } else { p };
    for j in 0..m {
        k.push(1.0 + BOOK[4] * sc(pk.p(1.0)));
        if j < nlogic {
            r.push(R_LOOP * s2 * kappa * (1.0 + BOOK[5] * sc(pk.p(1.0))));
            l.push(L_LOOP * s2 * kappa * (1.0 + 0.15 * if matches!(mode, Mode::Random(_)) { pk.p(0.0) * w } else { 0.0 }));
        } else {
            r.push(R_LOOP * s2 * kappa + RP * s2);
            l.push(5.0 * s2);
        }
    }
    let amp = d.m * geo.f0 * (1.0 + BOOK[3] * if matches!(mode, Mode::Random(_)) { pk.p(-1.0) * w } else { pk.p(-1.0) });
    let net = Net { cores, loops, diode: vec![stack; m], k, r, l, phi: vec![0.0; rung.ncore], psi: vec![0.0; rung.ncore], i: vec![0.0; m], v: vec![0.0; m] };
    Built { net, amp, rise: if mode == Mode::Fast { 1.0 } else { 2.0 }, nlogic }
}

/// one clock phase; returns the largest logic-loop current
fn run_phase(b: &mut Built, rung: &Rung, a_phase: bool, phase: f64, dt: f64, peak: &mut f64) {
    let mut drive = vec![0.0; rung.ncore];
    let ton = phase - 2.0;
    for step in 0..(phase / dt) as usize {
        let t = (step as f64 + 0.5) * dt;
        let pulse = (t / b.rise).min(1.0).min((ton - t).max(0.0));
        let mm = b.amp * pulse;
        for k in 0..rung.ncore {
            drive[k] = if rung.in_a[k] == a_phase { mm } else { 0.0 };
        }
        b.net.step(&drive, dt);
        if std::env::var("MM_TRACE").is_ok() && a_phase && step % 10 == 0 && b.net.phi[0] > 0.0 {
            eprintln!("    t {:.2} us: amp {:.1} loop0 i {:.4} A v {:.2} V | IA {:.3} IB {:.3} G1 {:.3}", t, mm, b.net.i[0], b.net.v[0], b.net.phi[0] / b.net.cores[0].flux, b.net.phi[1] / b.net.cores[1].flux, b.net.phi[3] / b.net.cores[3].flux);
        }
        for j in 0..b.nlogic {
            *peak = peak.max(b.net.i[j].abs());
        }
    }
}

#[derive(Clone, Copy, Default)]
struct Res {
    one: f64,   // smallest ONE (fraction of switching flux)
    zero: f64,  // largest ZERO
    wrong: usize,
    peak: f64,  // A
    runs: usize,
}

impl Res {
    fn new() -> Res {
        Res { one: 1.0, zero: 0.0, wrong: 0, peak: 0.0, runs: 0 }
    }
    fn margin(&self) -> f64 {
        self.one - self.zero
    }
    fn ok(&self) -> bool {
        self.wrong == 0 && self.margin() > 0.5
    }
}

/// Rung 0: words (a,b,c); Y = (a and not b) or c, read after four phases. State carries over from word to word.
fn run_r0(geo: &Geo, dio: &DiodeSpec, d: &Design, mode: Mode, w: f64, nwords: usize, seed: u64, dt: f64, early: bool) -> Res {
    let rung = rung0();
    let mut b = build(geo, dio, d, &rung, mode, w);
    let mut rng = Rng(seed.wrapping_mul(0x2545_F491_4F6C_DD1D) | 1);
    let mut res = Res::new();
    for k in 0..nwords {
        let word = if nwords <= 16 { if k < 8 { k } else { 15 - k } } else { ((rng.u() + 1.0) * 4.0) as usize % 8 };
        let (a, bb, c) = (word & 1 != 0, word & 2 != 0, word & 4 != 0);
        let want = (a && !bb) || c;
        for ph in 0..4 {
            if ph == 0 {
                for (core, bit) in [(0usize, a), (1, bb), (2, c)] {
                    if bit {
                        b.net.phi[core] = b.net.cores[core].flux;
                    }
                }
            }
            run_phase(&mut b, &rung, ph % 2 == 1, d.phase, dt, &mut res.peak);
            if std::env::var("MM_DEBUG").is_ok() {
                eprintln!("  word {word} (a{} b{} c{}) phase {ph}: {}  peak {:.3} A", a as u8, bb as u8, c as u8, (0..7).map(|k| format!("{}={:.2}", ["IA", "IB", "IC", "G1", "D1", "G2", "Y"][k], b.net.phi[k] / b.net.cores[k].flux)).collect::<Vec<_>>().join(" "), res.peak);
            }
        }
        let f = b.net.phi[6] / b.net.cores[6].flux;
        res.runs += 1;
        if want {
            res.one = res.one.min(f);
            if f < 0.5 {
                res.wrong += 1;
            }
        } else {
            res.zero = res.zero.max(f);
            if f > 0.5 {
                res.wrong += 1;
            }
        }
        if early && res.wrong > 0 {
            break;
        }
    }
    res
}

/// Rung 1: Q' = (Q or LD) and not (LD and not D); load 1, hold, load 0, hold, random operations. Q read after each cycle.
fn run_r1(geo: &Geo, dio: &DiodeSpec, d: &Design, mode: Mode, w: f64, cycles: usize, seed: u64, dt: f64, early: bool) -> Res {
    let rung = rung1();
    let mut b = build(geo, dio, d, &rung, mode, w);
    let mut sr = Rng(seed.wrapping_mul(0x2545_F491_4F6C_DD1D) | 1);
    let mut ops: Vec<(bool, bool)> = vec![];
    for k in 0..cycles {
        let op = if k == 0 { (true, true) } else if k == cycles * 2 / 5 { (true, false) } else if k < cycles * 4 / 5 { (false, sr.u() > 0.0) } else { (sr.u() > 0.55, sr.u() > 0.0) };
        ops.push(op);
    }
    let set = |b: &mut Built, op: (bool, bool)| {
        for (core, bit) in [(0usize, op.0), (1, op.1)] {
            if bit {
                b.net.phi[core] = b.net.cores[core].flux;
            }
        }
    };
    let mut res = Res::new();
    // initial B phase writes word 0
    set(&mut b, ops[0]);
    run_phase(&mut b, &rung, false, d.phase, dt, &mut res.peak);
    let mut q = false;
    for k in 0..cycles {
        run_phase(&mut b, &rung, true, d.phase, dt, &mut res.peak);
        if k + 1 < cycles {
            set(&mut b, ops[k + 1]);
        }
        run_phase(&mut b, &rung, false, d.phase, dt, &mut res.peak);
        let (ld, dd) = ops[k];
        q = if ld { dd } else { q };
        let f = b.net.phi[2] / b.net.cores[2].flux;
        res.runs += 1;
        if q {
            res.one = res.one.min(f);
            if f < 0.5 {
                res.wrong += 1;
            }
        } else {
            res.zero = res.zero.max(f);
            if f > 0.5 {
                res.wrong += 1;
            }
        }
        if early && res.wrong > 0 {
            break;
        }
    }
    res
}

// ------------------------------------------------------------------ search
#[derive(Clone)]
struct Eval {
    d: Design,
    r0c: Option<(Res, Res)>, // slow, fast corner
    r1c: Option<(Res, Res)>,
    peak: f64,
}

const LADDER: [f64; 9] = [8.0, 11.0, 14.0, 18.0, 24.0, 32.0, 44.0, 60.0, 84.0];

fn quick() -> bool {
    std::env::var("MM_QUICK").is_ok()
}

fn corners_r0(geo: &Geo, dio: &DiodeSpec, d: &Design, dt: f64) -> Option<(Res, Res)> {
    let s = run_r0(geo, dio, d, Mode::Slow, 1.0, 16, 1, dt, true);
    if !s.ok() {
        return None;
    }
    let f = run_r0(geo, dio, d, Mode::Fast, 1.0, 16, 1, dt, true);
    if !f.ok() {
        return None;
    }
    Some((s, f))
}

fn corners_r1(geo: &Geo, dio: &DiodeSpec, d: &Design, dt: f64, cycles: usize) -> Option<(Res, Res)> {
    let s = run_r1(geo, dio, d, Mode::Slow, 1.0, cycles, 1, dt, true);
    if !s.ok() {
        return None;
    }
    let f = run_r1(geo, dio, d, Mode::Fast, 1.0, cycles, 1, dt, true);
    if !f.ok() {
        return None;
    }
    Some((s, f))
}

/// Random builds at book spreads. Returns (rung 0 builds good, rung 1 builds good, builds, worst margins, peak current)
struct Robust {
    n: usize,
    g0: usize,
    g1: usize,
    one0: f64,
    zero0: f64,
    one1: f64,
    zero1: f64,
    peak: f64,
}

fn robust(geo: &Geo, dio: &DiodeSpec, d: &Design, builds: usize, w: f64) -> Robust {
    let mut r = Robust { n: builds, g0: 0, g1: 0, one0: 1.0, zero0: 0.0, one1: 1.0, zero1: 0.0, peak: 0.0 };
    for s in 0..builds as u64 {
        let a = run_r0(geo, dio, d, Mode::Random(s + 1), w, 40, s + 3, 0.05, false);
        if a.ok() {
            r.g0 += 1;
        }
        r.one0 = r.one0.min(a.one);
        r.zero0 = r.zero0.max(a.zero);
        let b = run_r1(geo, dio, d, Mode::Random(s + 1), w, 100, s + 7, 0.05, false);
        if b.wrong == 0 {
            r.g1 += 1;
        }
        r.one1 = r.one1.min(b.one);
        r.zero1 = r.zero1.max(b.zero);
        r.peak = r.peak.max(a.peak).max(b.peak);
    }
    r
}

struct Outcome {
    status: String,
    design: Option<Design>,
    geo: Option<Geo>,
    rob: Option<Robust>,
    corner0: bool,
    corner1: bool,
    peak: f64,
    rating: f64,
    tried: usize,
    note: String,
}

fn grid() -> (Vec<f64>, Vec<f64>, Vec<usize>, Vec<f64>) {
    if quick() {
        (vec![1.0], vec![1.0, 2.0], vec![1, 3], vec![BASE_PHASE])
    } else {
        // MM_SCALES: comma list of turn scales s (default 1,2,4); run again with 8,16 to search large turn counts
        let ss: Vec<f64> = std::env::var("MM_SCALES").ok().map(|v| v.split(',').filter_map(|x| x.trim().parse().ok()).collect()).unwrap_or(vec![1.0, 2.0, 4.0]);
        (vec![1.0, 2.0, 0.5], ss, vec![1, 2, 3, 5], vec![BASE_PHASE, 4.0 * BASE_PHASE])
    }
}

/// Search the design space of one core/diode pair.
fn search(core: &CoreMat, dio: &DiodeSpec, builds: usize) -> Outcome {
    let (zs, ss, nds, phases) = grid();
    let max_attempts = 6;
    let mut attempts = 0;
    let mut tried = 0;
    let mut best: Option<(i32, Outcome)> = None; // score, outcome
    let consider = |best: &mut Option<(i32, Outcome)>, score: i32, o: Outcome| {
        if best.as_ref().map_or(true, |(s, _)| score > *s) {
            *best = Some((score, o));
        }
    };
    'phases: for &phase in &phases {
        for &z in &zs {
            let geo = core.geo(z);
            for &s in &ss {
                for &nd in &nds {
                    // scan the clock ladder with the corner screens
                    let mut pass: Vec<(f64, bool, f64)> = vec![]; // (m, rung 1 corners also pass, peak)
                    for &m in LADDER.iter() {
                        let d = Design { z, s, nd, m, phase };
                        tried += 1;
                        if let Some((a, b)) = corners_r0(&geo, dio, &d, 0.1) {
                            let r1 = corners_r1(&geo, dio, &d, 0.1, 40);
                            let pk = a.peak.max(b.peak).max(r1.map_or(0.0, |(x, y)| x.peak.max(y.peak)));
                            pass.push((m, r1.is_some(), pk));
                        }
                    }
                    if pass.is_empty() {
                        continue;
                    }
                    let both: Vec<_> = pass.iter().filter(|p| p.1).cloned().collect();
                    let pool = if both.is_empty() { pass.clone() } else { both };
                    let (m, r1ok, pk) = pool[pool.len() / 2];
                    let d = Design { z, s, nd, m, phase };
                    let in_rating = dio.rating <= 0.0 || pk <= dio.rating;
                    let mk = |status: &str, rob: Option<Robust>, note: String| Outcome { status: status.to_string(), design: Some(d), geo: Some(geo), rob, corner0: true, corner1: r1ok, peak: pk, rating: dio.rating, tried: 0, note };
                    if !r1ok {
                        // rung 0 only so far; keep as a fallback
                        consider(&mut best, 10, mk("R0 ONLY (corners)", None, String::new()));
                        continue;
                    }
                    if attempts >= max_attempts {
                        consider(&mut best, if in_rating { 30 } else { 20 }, mk("MARGINAL (corners only)", None, String::new()));
                        continue;
                    }
                    attempts += 1;
                    let rb = robust(&geo, dio, &d, builds, 1.0);
                    if std::env::var("MM_VERBOSE").is_ok() {
                        eprintln!("  attempt: z {z} s {s} nd {nd} m {m} phase {phase}: window {:?} -> R0 {}/{} R1 {}/{} peak {:.3}", pass.iter().map(|p| (p.0 as i32, p.1)).collect::<Vec<_>>(), rb.g0, rb.n, rb.g1, rb.n, rb.peak.max(pk));
                    }
                    let good = |g: usize| g * 12 >= rb.n * 11; // at least 11 of 12
                    let (w0, w1) = (good(rb.g0), good(rb.g1));
                    let pk2 = pk.max(rb.peak);
                    let in_rating2 = dio.rating <= 0.0 || pk2 <= dio.rating;
                    let (score, status) = if w0 && w1 {
                        if in_rating2 { (100, "WORKS") } else { (80, "WORKS OVER RATING") }
                    } else if rb.g0 * 2 >= rb.n && rb.g1 * 2 >= rb.n {
                        (if in_rating2 { 60 } else { 50 }, "MARGINAL")
                    } else if w0 || rb.g0 * 2 >= rb.n {
                        (40, "R0 ONLY")
                    } else {
                        (30, "MARGINAL (corners only)")
                    };
                    let mut o = mk(status, Some(rb), String::new());
                    o.peak = pk2;
                    consider(&mut best, score, o);
                    if score == 100 {
                        break 'phases;
                    }
                }
            }
        }
        // the longer phase is only tried when the base phase found nothing that passes both rungs' corners
        if best.as_ref().map_or(false, |(s, _)| *s >= 30) {
            break;
        }
    }
    match best {
        Some((_, mut o)) => {
            o.tried = tried;
            o
        }
        None => Outcome { status: "NONE FOUND".into(), design: None, geo: None, rob: None, corner0: false, corner1: false, peak: 0.0, rating: dio.rating, tried, note: String::new() },
    }
}

// ------------------------------------------------------------------ output
fn csv_header() -> &'static str {
    "core,diode,status,z,turn_scale,N1,N2,Ni,diodes_per_loop,clock_At,clock_over_F0,phase_us,N0_turns_at_0.4A,flux_uWb,area_mm2,path_mm,F0_At,Gs_Atus,Sw_Apm_us,R0_builds_ok,R1_builds_ok,builds,R0_one_min,R0_zero_max,R1_one_min,R1_zero_max,peak_loop_A,diode_rating_A,designs_tried"
}

fn csv_row(core: &CoreMat, dio: &DiodeSpec, o: &Outcome) -> String {
    let mut f: Vec<String> = vec![core.name.clone(), dio.name.clone(), o.status.clone()];
    match (&o.design, &o.geo) {
        (Some(d), Some(g)) => {
            let clock = d.m * g.f0;
            for v in [d.z, d.s, 12.0 * d.s, 2.0 * d.s, 3.0 * d.s, d.nd as f64] {
                f.push(format!("{v}"));
            }
            f.push(format!("{clock:.3}"));
            f.push(format!("{:.1}", d.m));
            f.push(format!("{}", d.phase));
            f.push(format!("{}", (clock / 0.4).ceil()));
            f.push(format!("{:.3}", g.flux));
            f.push(format!("{:.1}", g.area_mm2));
            f.push(format!("{:.1}", g.path_mm));
            f.push(format!("{:.3}", g.f0));
            f.push(format!("{:.3}", g.gs));
            f.push(format!("{:.1}", core.sw()));
            match &o.rob {
                Some(r) => {
                    for v in [r.g0.to_string(), r.g1.to_string(), r.n.to_string(), format!("{:.2}", r.one0), format!("{:.2}", r.zero0), format!("{:.2}", r.one1), format!("{:.2}", r.zero1)] {
                        f.push(v);
                    }
                }
                None => {
                    for _ in 0..7 {
                        f.push(String::new());
                    }
                }
            }
            f.push(format!("{:.3}", o.peak));
        }
        _ => {
            for _ in 0..24 {
                f.push(String::new());
            }
        }
    }
    f.push(format!("{}", o.rating));
    f.push(format!("{}", o.tried));
    f.join(",")
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let arg = |k: &str, d: &str| args.iter().position(|a| a == k).and_then(|i| args.get(i + 1).cloned()).unwrap_or_else(|| d.to_string());
    let cores = load_cores(&arg("--cores", "params/cores.csv"));
    let diodes = load_diodes(&arg("--diodes", "params/diodes.csv"));
    let out = arg("--out", "results");
    let only = arg("--only", "");
    if args.iter().any(|a| a == "--list") {
        for c in &cores {
            let g = c.geo(1.0);
            println!("core {:40} Bs {:.3} T  F0 {:.3} At  Gs {:.3} At.us (Sw {:.1} A/m.us)  flux {:.2} uWb  area {:.1} mm2  path {:.1} mm", c.name, c.bs, g.f0, g.gs, c.sw(), g.flux, g.area_mm2, g.path_mm);
        }
        for d in &diodes {
            println!("diode {:40} rating {} A", d.name, d.rating);
        }
        return;
    }
    if args.iter().any(|a| a == "--check") {
        // the demo: 2714A core, 5 x 1N4148, clock 34 units = 3.825 At, L 70, 47 ohm probe (sdloop rung1 with R2_SIL=5 R2_N0=34 R2_RP=47)
        let c = cores.iter().find(|c| c.name.starts_with("2714A")).expect("2714A");
        let si = diodes.iter().find(|d| d.name.starts_with("Silicon")).expect("silicon");
        let g = c.geo(1.0);
        let d = Design { z: 1.0, s: 1.0, nd: 5, m: 34.0 * 0.1125 / g.f0, phase: BASE_PHASE };
        for (nm, md) in [("slow", Mode::Slow), ("fast", Mode::Fast), ("rand1", Mode::Random(1)), ("rand2", Mode::Random(2))] {
            let a = run_r0(&g, si, &d, md, 1.0, 40, 3, 0.05, false);
            let b = run_r1(&g, si, &d, md, 1.0, 100, 7, 0.05, false);
            println!("check {nm}: rung0 words {} wrong {} one {:.2} zero {:.2} peak {:.2} A | rung1 cycles {} wrong {} one {:.2} zero {:.2} peak {:.2} A", a.runs, a.wrong, a.one, a.zero, a.peak, b.runs, b.wrong, b.one, b.zero, b.peak);
        }
        return;
    }
    if let Some(i) = args.iter().position(|a| a == "--probe") {
        // --probe CORE DIODE z s nd m phase : rung 0, slow corner, 8 words, with the per-phase core fluxes (MM_DEBUG=1)
        let c = cores.iter().find(|c| c.name.contains(args[i + 1].as_str())).expect("core");
        let dd = diodes.iter().find(|d| d.name.contains(args[i + 2].as_str())).expect("diode");
        let v: Vec<f64> = args[i + 3..i + 8].iter().map(|x| x.parse().unwrap()).collect();
        let g = c.geo(v[0]);
        let d = Design { z: v[0], s: v[1], nd: v[2] as usize, m: v[3], phase: v[4] };
        println!("{}: flux {:.2} uWb F0 {:.3} At Gs {:.3} At.us clock {:.2} At", c.name, g.flux, g.f0, g.gs, d.m * g.f0);
        let mode = if args.iter().any(|a| a == "--fast") { Mode::Fast } else { Mode::Slow };
        let r = run_r0(&g, dd, &d, mode, 1.0, 8, 1, 0.05, false);
        println!("rung0: wrong {} one {:.2} zero {:.2} peak {:.3} A", r.wrong, r.one, r.zero, r.peak);
        return;
    }
    let builds = envf("MM_BUILDS", 12.0) as usize;
    let threads = envf("MM_THREADS", 2.0) as usize;
    let mut jobs = vec![];
    for (ci, c) in cores.iter().enumerate() {
        for (di, d) in diodes.iter().enumerate() {
            if only.is_empty() || format!("{} | {}", c.name, d.name).contains(&only) {
                jobs.push((ci, di));
            }
        }
    }
    let next = AtomicUsize::new(0);
    let rows: Mutex<Vec<(usize, String)>> = Mutex::new(vec![]);
    std::thread::scope(|sc| {
        for _ in 0..threads {
            sc.spawn(|| loop {
                let j = next.fetch_add(1, Ordering::SeqCst);
                if j >= jobs.len() {
                    break;
                }
                let (ci, di) = jobs[j];
                let o = search(&cores[ci], &diodes[di], builds);
                let line = csv_row(&cores[ci], &diodes[di], &o);
                eprintln!("[{}/{}] {} | {} -> {}", j + 1, jobs.len(), cores[ci].name, diodes[di].name, o.status);
                rows.lock().unwrap().push((j, line));
            });
        }
    });
    let mut r = rows.into_inner().unwrap();
    r.sort_by_key(|x| x.0);
    let mut text = String::from(csv_header());
    text.push('\n');
    for (_, l) in r {
        text.push_str(&l);
        text.push('\n');
    }
    std::fs::create_dir_all(&out).ok();
    let path = format!("{out}/matrix.csv");
    std::fs::write(&path, text).expect("write matrix.csv");
    eprintln!("wrote {path}");
}
