//! Anticoincidence select array with real row and column lines: 16 x 16 select cores, each with a row winding (10 turns, mmf toward ONE),
//! a column winding (10 turns, mmf toward ZERO), the DC bias (toward ZERO) and, for the selected word only, the 8-turn output loop through
//! its 8 memory cores. Every line is a loop through its 16 cores with its own resistance, leakage inductance and a driver: a battery
//! LN_VB behind a series resistor chosen for 0.75 A (current source), switched on with a ramp LN_TSW. The cores couple the lines
//! (net.rs: loop emf = -sum n dflux/dt), so the row-column cancellation, the transformer action of the switching core on its row and
//! column lines, and the skew between the drivers are all in the model. Run: `sdloop chain lines`.
//! Env: LN_L (uH per line) LN_RL (ohm per line) LN_VB LN_TSW LN_SKEW (start times spread uniformly over 0..LN_SKEW us per driver) LN_MIS (column current error)
//! LN_SEED (0: no spreads) LN_W LN_SEL "r,c" LN_DW (bias At) LN_DR (net read At) LN_TR (pulse us) LN_STORED LN_NEW LN_COLR (ohm of the selected, undriven column loop; default = line + driver resistor, 1e4 = open)
use super::cuox::Diode;
use super::net::{Core, Net};
use super::{BOOK, MID};

fn envf(k: &str, d: f64) -> f64 { std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d) }

struct Rng(u64);
impl Rng {
    fn unit(&mut self) -> f64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        (self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11) as f64 / (1u64 << 52) as f64 - 1.0
    }
}

fn ramp(t: f64, t0: f64, tsw: f64) -> f64 { ((t - t0) / tsw).clamp(0.0, 1.0) }

pub struct Out {
    pub s_mid: f64, pub s_end: f64, pub left: f64, pub w_one: f64, pub w_zero: f64,
    pub us_peak: f64, pub us_end: f64, pub n_bad: usize, pub unsel_peak_mmf: f64, pub t90: f64, pub i_peak: f64, pub keep_mem: f64, pub pk: [f64; 4],
}

pub fn run_once(seed: u64, quiet: bool) -> Out {
    const N: usize = 16;
    const NB: usize = 8;
    let l = envf("LN_L", 5.0);
    let rl = envf("LN_RL", 1.1);
    let vb = envf("LN_VB", 40.0);
    let tsw = envf("LN_TSW", 0.2);
    let skew = envf("LN_SKEW", 0.0);
    let mis = envf("LN_MIS", 0.0);
    let w = envf("LN_W", 1.0);
    let dw = envf("LN_DW", 2.5);
    let dr = envf("LN_DR", 5.0);
    let tr = envf("LN_TR", 12.0);
    let fb = envf("LN_FB", 0.15);
    let stored = envf("LN_STORED", 170.0) as u8;
    let newd = envf("LN_NEW", 85.0) as u8;
    let col0 = envf("LN_COL0", 0.0) > 0.5;
    let sel_s = std::env::var("LN_SEL").unwrap_or("5,9".into());
    let mut it = sel_s.split(',').map(|s| s.parse::<usize>().unwrap());
    let (sr, sc) = (it.next().unwrap(), it.next().unwrap());
    let nt = 10.0; // turns of the row and column windings
    let ns2 = 8.0;
    let i_row = (dr + dw) / nt; // 0.75 A
    let rd = vb / i_row - rl; // series resistor of the driver
    let mut rng = Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1);
    let mut u = |x: f64| if seed == 0 { 0.0 } else { w * x * rng.unit() };
    let phim = MID[0];
    let sqs = envf("LN_SQ", 0.9);
    let phis = 3.2 * NB as f64 / ns2 * phim;
    let mut cores: Vec<Core> = Vec::new();
    for _ in 0..N * N {
        cores.push(Core { flux: phis * (1.0 + u(BOOK[0])), threshold: MID[1] * (1.0 + u(BOOK[1])), gs: MID[2] * (1.0 + u(BOOK[2])), squareness: sqs });
    }
    for _ in 0..2 * NB {
        cores.push(Core { flux: phim * (1.0 + u(BOOK[0])), threshold: MID[1] * (1.0 + u(BOOK[1])), gs: MID[2] * (1.0 + u(BOOK[2])), squareness: sqs });
    }
    let s = |r: usize, c: usize| r * N + c;
    let m = |b: usize| N * N + b;
    let pm = |b: usize| N * N + NB + b;
    let (pr, pc) = (sr, (sc + 1) % N); // probe: unselected word in the selected row
    let mut loops: Vec<Vec<(usize, f64)>> = Vec::new();
    for r in 0..N { loops.push((0..N).map(|c| (s(r, c), nt)).collect()); }
    for c in 0..N { loops.push((0..N).map(|r| (s(r, c), -nt)).collect()); }
    let out_loop = loops.len();
    loops.push({ let mut v = vec![(s(sr, sc), ns2)]; for b in 0..NB { v.push((m(b), 1.0)); } v });
    let probe_loop = loops.len();
    loops.push({ let mut v = vec![(s(pr, pc), ns2)]; for b in 0..NB { v.push((pm(b), 1.0)); } v });
    let mut net = Net::new(cores, loops, Diode::Short, 1.0, rl + rd, l);
    net.r[out_loop] = 3.5 * (1.0 + u(0.2));
    let colr = envf("LN_COLR", rl + rd);
    net.r[N + sc] = colr;
    net.l[out_loop] = 1.0;
    net.r[probe_loop] = 3.5;
    net.l[probe_loop] = 1.0;
    for b in 0..NB { net.phi[m(b)] = if (stored >> b) & 1 == 1 { net.cores[m(b)].flux } else { 0.0 }; net.phi[pm(b)] = if (stored >> b) & 1 == 1 { net.cores[pm(b)].flux } else { 0.0 }; }
    // start and stop times of the 32 drivers
    let mut jr = Rng(seed.wrapping_mul(0xD1B5_4A32_D192_ED03) | 3);
    let ton: Vec<f64> = (0..2 * N).map(|_| skew * (1.0 + jr.unit()) / 2.0).collect();
    let toff: Vec<f64> = (0..2 * N).map(|_| skew * (1.0 + jr.unit()) / 2.0).collect();
    let tw = tr;
    let tend = tr + 4.0 + 12.0;
    let dt = 0.02;
    let steps = (tend / dt) as usize;
    let mut drive = vec![0.0; N * N + 2 * NB];
    let mut o = Out { s_mid: 1.0, s_end: 0.0, left: 0.0, w_one: 1.0, w_zero: 0.0, us_peak: 0.0, us_end: 0.0, n_bad: 0, unsel_peak_mmf: f64::NEG_INFINITY, t90: f64::NAN, i_peak: 0.0, keep_mem: 0.0, pk: [0.0; 4] };
    let fbv: Vec<f64> = (0..NB).map(|_| fb * (1.0 + u(0.111))).collect();
    let mut printed = 0.0;
    for k in 0..steps {
        let t = (k as f64 + 0.5) * dt;
        for c in 0..N * N { drive[c] = dw; }
        for r in 0..N {
            let on = ramp(t, ton[r], tsw) - ramp(t, tr + toff[r], tsw);
            net.emf[r] = if r == sr { vb * on } else { 0.0 };
        }
        for c in 0..N {
            let on = ramp(t, ton[N + c], tsw) - ramp(t, tr + toff[N + c], tsw);
            net.emf[N + c] = if c == sc && !col0 { 0.0 } else if c == sc { 0.0 } else { vb * (1.0 - mis) * on };
        }
        // write window: information current while the select core returns
        let pi = if t > tw - 0.5 && t < tw - 0.5 + 13.0 { 1.0 } else { 0.0 };
        for b in 0..NB {
            let d = if (newd >> b) & 1 == 1 { -fbv[b] } else { fbv[b] } * pi;
            drive[m(b)] = d;
            drive[pm(b)] = d;
        }
        net.step(&drive, dt);
        o.i_peak = o.i_peak.max(net.i[sr].abs());
        { let ip = net.i[probe_loop]; let q = if t < tw { 0 } else { 2 }; o.pk[q] = o.pk[q].max(ip); o.pk[q + 1] = o.pk[q + 1].min(ip); }
        if o.t90.is_nan() && net.i[sr] >= 0.9 * i_row { o.t90 = t; }
        for r in 0..N { for c in 0..N {
            if r == sr && c == sc { continue; }
            let f = net.phi[s(r, c)] / net.cores[s(r, c)].flux;
            o.us_peak = o.us_peak.max(f);
            let mmf = nt * (net.i[r] - net.i[N + c]) - dw;
            if t < tw { o.unsel_peak_mmf = o.unsel_peak_mmf.max(mmf / net.cores[s(r, c)].threshold); }
        }}
        if (t - (tw - 1.0)).abs() < 0.5 * dt {
            o.s_mid = net.phi[s(sr, sc)] / net.cores[s(sr, sc)].flux;
            for b in 0..NB { o.left = o.left.max(net.phi[m(b)] / net.cores[m(b)].flux); }
        }
        if !quiet && t >= printed {
            printed += 1.0;
            println!("  t {t:5.1}  row {:+.3} A  col(sel) {:+.3} A  col(other) {:+.3} A  S {:.3}  mem0 {:.2} mem1 {:.2}  out {:+.3} A  probe S {:.3} out {:+.3} A pm1 {:.3}", net.i[sr], net.i[N + sc], net.i[N + (sc + 1) % N], net.phi[s(sr, sc)] / net.cores[s(sr, sc)].flux, net.phi[m(0)] / net.cores[m(0)].flux, net.phi[m(1)] / net.cores[m(1)].flux, net.i[out_loop], net.phi[s(pr, pc)] / net.cores[s(pr, pc)].flux, net.i[probe_loop], net.phi[pm(1)] / net.cores[pm(1)].flux);
        }
    }
    o.s_end = net.phi[s(sr, sc)] / net.cores[s(sr, sc)].flux;
    for r in 0..N { for c in 0..N {
        if r == sr && c == sc { continue; }
        let f = net.phi[s(r, c)] / net.cores[s(r, c)].flux;
        o.us_end = o.us_end.max(f);
        if f > 0.05 { o.n_bad += 1; }
    }}
    for b in 0..NB {
        let sb = if (stored >> b) & 1 == 1 { 1.0 } else { 0.0 };
        o.keep_mem = o.keep_mem.max((net.phi[pm(b)] / net.cores[pm(b)].flux - sb).abs());
    }
    for b in 0..NB {
        let f = net.phi[m(b)] / net.cores[m(b)].flux;
        if (newd >> b) & 1 == 1 { o.w_one = o.w_one.min(f); } else { o.w_zero = o.w_zero.max(f); }
    }
    o
}

pub fn run() {
    let trials = envf("LN_TRIALS", 1.0) as usize;
    let seed0 = envf("LN_SEED", 0.0) as u64;
    println!("lines: L {} uH, R {} ohm per line, battery {} V, switch ramp {} us, start times spread over 0 to {} us per driver, column current error {}, bias {} At, net read {} At",
        envf("LN_L", 5.0), envf("LN_RL", 1.1), envf("LN_VB", 40.0), envf("LN_TSW", 0.2), envf("LN_SKEW", 0.0), envf("LN_MIS", 0.0), envf("LN_DW", 2.5), envf("LN_DR", 5.0));
    let mut worst: Option<Out> = None;
    let mut pass = 0;
    let mut kmax = 0.0f64;
    for t in 0..trials {
        let seed = if seed0 == 0 && trials == 1 { 0 } else { seed0 + t as u64 + 1 };
        let o = run_once(seed, trials > 1);
        let ok = o.s_mid > 0.95 && o.s_end < 0.05 && o.left < 0.05 && o.w_one > 0.95 && o.w_zero < 0.05 && o.n_bad == 0 && o.keep_mem < 0.05;
        if ok { pass += 1; }
        kmax = kmax.max(o.keep_mem);
        println!("seed {seed}: {}  S after read {:.3}, end {:.3}; memory left {:.3}, write ONE {:.3} ZERO {:.3}; unselected select cores: peak flux {:.3}, end {:.3}, {} above 0.05; peak unselected net mmf {:.2} F0; memory of the same-row neighbour word changed by {:.3}; row current peak {:.3} A, 90% at {:.2} us; probe loop current read {:+.3}..{:+.3} A, write {:+.3}..{:+.3} A",
            if ok { "PASS" } else { "FAIL" }, o.s_mid, o.s_end, o.left, o.w_one, o.w_zero, o.us_peak, o.us_end, o.n_bad, o.unsel_peak_mmf, o.keep_mem, o.i_peak, o.t90, o.pk[1], o.pk[0], o.pk[3], o.pk[2]);
        if worst.as_ref().map_or(true, |w| o.us_peak > w.us_peak) { worst = Some(o); }
    }
    if trials > 1 { println!("{pass}/{trials} builds pass; worst unselected peak flux {:.3}, worst neighbour-word change {:.3}", worst.as_ref().unwrap().us_peak, kmax); }
}

/// Start-time spread of one driver stage: a control core (29-turn clock drive, half-sine) hands its
/// output to the control winding of a series switch core (blocks the battery for N*flux/VB).
/// Reports the spread over builds of (a) when the control loop current reaches 0.05 A and
/// (b) when the switch core has moved 5 % of its flux, plus the blocking time.
pub fn run_skew() {
    let trials = envf("SK_TRIALS", 2000.0) as usize;
    let w = envf("SK_W", 1.0);
    let ipk = envf("SK_IPK", 0.5);
    let period = envf("SK_PHASE", 28.0);
    let nsw = envf("SK_NSW", 10.0);
    let phisw = envf("SK_PHISW", 3.2);
    let vb = envf("SK_VB", 40.0);
    let mut rng = Rng(0x1234_5678_9ABC_DEF1);
    let (mut ta, mut tb): (Vec<f64>, Vec<f64>) = (vec![], vec![]);
    for _ in 0..trials {
        let mut u = |x: f64| w * x * rng.unit();
        let mk = |flux: f64, u: &mut dyn FnMut(f64) -> f64| Core { flux: flux * (1.0 + u(BOOK[0])), threshold: MID[1] * (1.0 + u(BOOK[1])), gs: MID[2] * (1.0 + u(BOOK[2])), squareness: 0.9 };
        let c = mk(MID[0], &mut u);
        let s = mk(phisw, &mut u);
        let mut net = Net::new(vec![c, s], vec![vec![(0, 31.0), (1, nsw)]], Diode::Short, 1.0, 0.5, 1.0);
        let drive_gain = 29.0 * ipk * (1.0 + u(BOOK[5] * 0.0));
        let dt = 0.01;
        net.phi[0] = net.cores[0].flux;
        let (mut a, mut b) = (f64::NAN, f64::NAN);
        for k in 0..(period / dt) as usize {
            let t = (k as f64 + 0.5) * dt;
            let d = drive_gain * (std::f64::consts::PI * t / period).sin();
            net.step(&[d, 0.0], dt);
            if a.is_nan() && net.i[0] >= 0.05 { a = t; }
            if b.is_nan() && net.phi[1] >= 0.05 * net.cores[1].flux { b = t; }
        }
        ta.push(a); tb.push(b);
    }
    let stat = |v: &Vec<f64>| { let ok: Vec<f64> = v.iter().cloned().filter(|x| !x.is_nan()).collect(); let n = ok.len() as f64; let m = ok.iter().sum::<f64>() / n; let sd = (ok.iter().map(|x| (x - m) * (x - m)).sum::<f64>() / n).sqrt(); let lo = ok.iter().cloned().fold(f64::MAX, f64::min); let hi = ok.iter().cloned().fold(f64::MIN, f64::max); (m, sd, hi - lo, ok.len()) };
    let (m1, s1, r1, n1) = stat(&ta);
    let (m2, s2, r2, n2) = stat(&tb);
    println!("control loop current 0.05 A: mean {m1:.2} us, sd {s1:.3}, range {r1:.2} ({n1} of {trials})");
    println!("switch core 5 % moved: mean {m2:.2} us, sd {s2:.3}, range {r2:.2} ({n2} of {trials})");
    println!("blocking time N*flux/VB = {:.2} us nominal; flux spread +-{:.1} % gives +-{:.3} us", nsw * phisw / vb, BOOK[0] * 100.0, BOOK[0] * nsw * phisw / vb);
}
