//! Layer 2: the physical core netlist as an analog circuit. Every physical core becomes a switching core with its own drawn
//! spreads; every sender gets diode loops (silicon stacks, loop L and R) into its receivers' windings, built like the demo
//! rungs (sdloop rung2). Step s of a tick drives the cores of level s with a clock pulse (a read: it clears them and pushes
//! their stored ONE through the loops into level s+1). Registers, read data, reset and ONE cores are written digitally at the
//! start of the tick (switch-written, as in the demo); the capture loops into the register cores are analog.
//! Each core is compared with the digital reference (`Phys::eval`) just before it is read.
//!
//! Env (all optional): NS_AMODE slow | fast | rand:SEED (default rand:1), NS_AW spread multiple (1 = book), NS_AN0 clock
//! ampere-turns in 0.1125 A units (34), NS_AL loop L uH (70), NS_ASIL diodes per loop (5), NS_AN1/AN2/ANI turns 12/2/3,
//! NS_AKPHI core flux scale 14.4, NS_AKF threshold scale 1, NS_AKGS switching constant scale 1, NS_APHASE us (14), NS_ADT us (0.05),
//! NS_AKR loop R scale 1.6.
use crate::phys::{Phys, PK};

const MID: [f64; 6] = [0.320, 0.210, 0.5075, 0.1125, 1.0, 1.75];
const BOOK: [f64; 6] = [0.078, 0.048, 0.074, 0.111, 0.15, 0.43];

fn envf(k: &str, d: f64) -> f64 {
    std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d)
}

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Mode {
    Slow,
    Fast,
    Random(u64),
}

#[derive(Clone, Copy)]
struct ACore {
    flux: f64,
    thr: f64,
    gs: f64,
    sq: f64,
}
impl ACore {
    fn switched(&self, old: f64, f: f64, dt: f64) -> f64 {
        let over = if f > self.thr { f - self.thr } else if f < -self.thr { f + self.thr } else { 0.0 };
        (old + dt * self.flux * over / self.gs).clamp(0.0, self.flux)
    }
    fn reversible(&self, f: f64) -> f64 {
        let d = self.flux * (1.0 - self.sq) / (1.0 + self.sq);
        d * (f / (5.0 * self.thr)).clamp(-1.0, 1.0)
    }
}

struct ALoop {
    w: Vec<(usize, f64)>, // sender first (N1 turns), then receiver windings
    sender: usize,
    level: usize,
    k: f64,
    r: f64,
    l: f64,
    cap: f64,
    i: f64,
    v: f64,
    pi: f64,
    pv: f64,
    peak: f64,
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

#[derive(Default, Clone)]
pub struct KindStat {
    pub n: usize,
    pub bad: usize,
    pub min_one: f64,
    pub max_zero: f64,
}

pub struct Analog {
    reg_pre: std::collections::HashMap<usize, f64>,
    cores: Vec<ACore>,
    phi: Vec<f64>,
    psi: Vec<f64>,
    loops: Vec<ALoop>,
    level: Vec<usize>,
    by_level: Vec<Vec<usize>>,
    send_by_level: Vec<Vec<usize>>,
    amp: Vec<f64>,
    rise: f64,
    phase: f64,
    dt: f64,
    ph_n: usize,
    ling: Vec<usize>,
    pub kinds: Vec<(String, KindStat)>,
    pub ticks: usize,
    pub ticks_bad_core: usize,
    pub ticks_bad_out: usize,
    pub first_bad: Vec<(usize, String)>,
    reg_pairs: Vec<(usize, usize)>, // (capture core, register copy core)
    taps: Vec<usize>,
    pub peak_i: f64,
    pub n_loops: usize,
    sine: Option<[f64; 7]>,       // NS_ASINE: [bus peak V, clock turns, max cores per string, wire ohm per core, rectifier V, rectifier ohm, choke spread]
    sine_stat: (f64, f64, usize),  // min and max peak string current (A), strings simulated
    pub out: Vec<(usize, bool)>,
    pub closed: bool,
    pub diverged: usize,
}

fn kind_of(ph: &Phys, i: usize) -> usize {
    let c = &ph.cores[i];
    match c.k {
        PK::Src => 0,
        PK::One => 1,
        PK::Inh if c.is_not => 2,
        PK::Inh => 3,
        PK::Or => 4,
        PK::Dly => 5,
    }
}
const KNAMES: [&str; 6] = ["source/register", "ONE", "NOT", "inhibit", "OR", "delay"];

pub fn parse_mode() -> Mode {
    match std::env::var("NS_AMODE").unwrap_or("rand:1".to_string()).as_str() {
        "slow" => Mode::Slow,
        "fast" => Mode::Fast,
        s => Mode::Random(s.strip_prefix("rand:").and_then(|v| v.parse().ok()).unwrap_or(1)),
    }
}

impl Analog {
    pub fn new(ph: &Phys, nin: usize, mode: Mode) -> Analog {
        let w = envf("NS_AW", 1.0);
        let (n1, n2, ni) = (envf("NS_AN1", 12.0), envf("NS_AN2", 2.0), envf("NS_ANI", 3.0));
        let (l, sil, kr) = (envf("NS_AL", 70.0), envf("NS_ASIL", 5.0), envf("NS_AKR", 1.6));
        let (kphi, kf, kgs) = (envf("NS_AKPHI", 14.4), envf("NS_AKF", 1.0), envf("NS_AKGS", 1.0));
        let n0eq = envf("NS_AN0", 34.0);
        let mut rng = Rng(match mode { Mode::Random(s) => s.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1, _ => 1 });
        let mut pick = |slow: f64| match mode { Mode::Slow => slow, Mode::Fast => -slow, Mode::Random(_) => rng.u() * w };
        let nphys = ph.cores.len();
        let mut cores: Vec<ACore> = vec![];
        let mut mkcore = |pick: &mut dyn FnMut(f64) -> f64| {
            let flux = MID[0] * kphi * (1.0 + BOOK[0] * if let Mode::Random(_) = mode { pick(0.0) } else { 0.0 });
            let thr = kf * match mode {
                Mode::Slow => MID[1] * (1.0 + BOOK[1]),
                Mode::Fast => 0.15,
                Mode::Random(_) => 0.185 + 0.035 * pick(0.0),
            };
            let gs = kgs * MID[2] * (1.0 + BOOK[2] * pick(1.0));
            ACore { flux, thr, gs, sq: envf("NS_ASQ", 0.9) }
        };
        for _ in 0..nphys {
            cores.push(mkcore(&mut pick));
        }
        // consumers per sender
        let mut cons: Vec<Vec<(usize, f64)>> = vec![vec![]; nphys];
        for (i, c) in ph.cores.iter().enumerate() {
            match c.k {
                PK::Src | PK::One => {}
                PK::Dly => cons[c.a].push((i, n2)),
                PK::Or => {
                    cons[c.a].push((i, n2));
                    cons[c.b].push((i, n2));
                }
                PK::Inh => {
                    cons[c.a].push((i, n2));
                    if envf("NS_ANOB", 0.0) < 0.5 {
                        cons[c.b].push((i, -ni));
                    }
                }
            }
        }
        // sinks: capture core -> register copy (analog), taps -> a dummy external receiver
        let mut reg_pairs = vec![];
        for (j, caps) in ph.capture.iter().enumerate() {
            for (cidx, &cc) in caps.iter().enumerate() {
                let rc = ph.copies[nin + j][cidx];
                cons[cc].push((rc, n2));
                reg_pairs.push((cc, rc));
            }
        }
        let mut taps = vec![];
        for &(_, tc) in &ph.taps {
            let d = cores.len();
            cores.push(mkcore(&mut pick));
            cons[tc].push((d, n2));
            taps.push(tc);
        }
        let nt = cores.len();
        let mut level = vec![0usize; nt];
        for i in 0..nphys {
            level[i] = ph.cores[i].level;
        }
        // Src/ONE cores are read one step before their consumers, whatever nominal level they carry
        let mut mism = 0;
        for i in 0..nphys {
            if matches!(ph.cores[i].k, PK::Src | PK::One) && !cons[i].is_empty() {
                let lv: Vec<usize> = cons[i].iter().map(|&(c, _)| ph.cores[c.min(nphys - 1)].level).collect();
                let mn = *lv.iter().min().unwrap();
                if lv.iter().any(|&x| x != mn) { mism += 1; }
                level[i] = mn.saturating_sub(1);
            }
        }
        if mism > 0 { eprintln!("analog: {mism} source/ONE cores feed consumers at different levels (read at the earliest)"); }
        // dummy receivers read after their sender
        for (d, &tc) in (nphys..nt).zip(taps.iter()) {
            level[d] = ph.cores[tc].level + 1;
        }
        let tmax = ph.t + 2;
        let mut loops: Vec<ALoop> = vec![];
        for s in 0..nphys {
            // a loop with an inhibit (negative) winding carries only that winding: two inhibit receivers in one loop add their
            // emf in the idle ZERO sender's loop and choke each other (netlist_sim/ANALOG.md); a core drives at most two loops anyway
            let sp = envf("NS_ASPLIT", 0.0);
            // NS_ASPLIT=1: any inhibit winding gets its own loop (every receiver of that sender gets its own loop); =2: only when the sender has two or more inhibit windings
            let nneg = cons[s].iter().filter(|&&(_, n)| n < 0.0).count();
            let split = (sp > 0.5 && sp < 1.5 && nneg >= 1) || (sp > 1.5 && nneg >= 2);
            let chunks: Vec<Vec<(usize, f64)>> = if split { cons[s].iter().map(|&x| vec![x]).collect() } else { cons[s].chunks(2).map(|c| c.to_vec()).collect() };
            for chunk in chunks.iter() {
                let mut w = vec![(s, n1)];
                w.extend(chunk.iter().cloned());
                let k = sil * (1.0 + BOOK[4] * pick(1.0));
                loops.push(ALoop {
                    w,
                    sender: s,
                    level: level[s],
                    k,
                    r: MID[5] * kr * (1.0 + BOOK[5] * pick(1.0)),
                    l: l * (1.0 + 0.15 * pick(0.0)),
                    cap: { let a = envf("NS_ACUOX", 0.0); if a > 0.0 { envf("NS_ACUCAP", 0.02) * a } else { 4.0e-6 / sil } },   // uF: Cu2O disc 0.02 uF per cm2 (MATERIAL_MATRIX.md)
                    i: 0.0,
                    v: 0.0,
                    pi: 0.0,
                    pv: 0.0,
                    peak: 0.0,
                });
            }
        }
        let mut by_level = vec![vec![]; tmax + 1];
        for i in 0..nt {
            by_level[level[i].min(tmax)].push(i);
        }
        let mut send_by_level = vec![vec![]; tmax + 1];
        for (m, lp) in loops.iter().enumerate() {
            send_by_level[lp.level.min(tmax)].push(m);
        }
        let amp = (0..=tmax).map(|_| n0eq * MID[3] * (1.0 + BOOK[3] * pick(-1.0))).collect();
        let rise = if mode == Mode::Fast { 1.0 } else { 2.0 };
        let phase = envf("NS_APHASE", if envf("NS_ASINE", 0.0) > 0.5 { 28.0 } else { 14.0 });
        let dt = envf("NS_ADT", 0.05);
        let kinds = KNAMES.iter().map(|s| (s.to_string(), KindStat { min_one: 9.0, ..Default::default() })).collect();
        let n_loops = loops.len();
        if std::env::var("NS_ADUMP").is_ok() {
            // structure of every physical core: kind, level, loops it sends (receivers per loop), inputs
            let mut sent: Vec<Vec<usize>> = vec![vec![]; nt];
            for (m, lp) in loops.iter().enumerate() { sent[lp.sender].push(m); }
            let kname = |k: &PK| match k { PK::Src => "SRC", PK::One => "ONE", PK::Dly => "DLY", PK::Or => "OR", PK::Inh => "INH" };
            for i in 0..nphys {
                let c = &ph.cores[i];
                let shape: Vec<String> = sent[i].iter().map(|&m| format!("{}", loops[m].w.len() - 1)).collect();
                let rc = reg_pairs.iter().filter(|&&(cc, _)| cc == i).count();
                let isc = reg_pairs.iter().any(|&(_, r)| r == i);
                println!("DUMP core {i} {} lvl {} a {} b {} loops {} recv [{}] capture_of_copies {} is_copy {}", kname(&c.k), level[i], c.a, c.b, sent[i].len(), shape.join(","), rc, isc);
            }
        }
        Analog {
            cores, phi: vec![0.0; nt], psi: vec![0.0; nt], loops, level, by_level, send_by_level, amp, rise, phase, dt,
            reg_pre: Default::default(), ph_n: nphys, ling: vec![], kinds, ticks: 0, ticks_bad_core: 0, ticks_bad_out: 0, first_bad: vec![], reg_pairs, taps,
            peak_i: 0.0, n_loops, sine: if envf("NS_ASINE", 0.0) > 0.5 { Some([envf("NS_ASV", 60.0), envf("NS_ASN0", 29.0), envf("NS_ASNMAX", 70.0), envf("NS_ASRW", 0.15), envf("NS_ASVF", 0.5), envf("NS_ASRD", 2.0), envf("NS_ASSPREAD", 0.1)]) } else { None }, sine_stat: (9.0, 0.0, 0), out: vec![], closed: envf("NS_ACLOSED", 0.0) > 0.5, diverged: 0,
        }
    }

    fn diode_v(x: f64, k: f64) -> f64 {
        // NS_ACUOX = disc area in cm2: Cu2O disc (knee 0.43 V, 1.1 ohm.cm2 slope, reverse 11000 ohm.cm2, cuox.rs NOMINAL) instead of silicon; k scales it
        static CUOX: std::sync::OnceLock<f64> = std::sync::OnceLock::new();
        let a = *CUOX.get_or_init(|| envf("NS_ACUOX", 0.0));
        if a > 0.0 {
            return if x > 0.0 { k * (0.43 * (1.0 - (-x / (0.005 * a)).exp()) + x * 1.1 / a) } else { x * envf("NS_ACUREV", 11000.0) / a };
        }
        if x > 0.0 { k * (1.752 * 0.02585 * (1.0 + x / 2.52e-9).ln() + x * 0.568) } else { x * 1e7 }
    }

    /// Run one tick against the reference values `v` (bit 0 of each entry; sources already set). `ph` supplies kinds and capture.
    pub fn tick(&mut self, ph: &Phys, v: &[u64], tick_no: usize) {
        let nphys = self.ph_n;
        // digital writes: sources and ONE cores
        for i in 0..nphys {
            if matches!(ph.cores[i].k, PK::Src | PK::One) {
                let one = ph.cores[i].k == PK::One || (v[i] & 1) == 1;
                self.phi[i] = if one { self.cores[i].flux } else { 0.0 };
                self.psi[i] = 0.0;
            }
        }
        for lp in self.loops.iter_mut() {
            lp.i = 0.0;
            lp.v = 0.0;
            lp.pi = 0.0;
            lp.pv = 0.0;
            lp.peak = 0.0;
        }
        let carry: Vec<f64> = (0..self.cores.len()).map(|i| self.phi[i] / self.cores[i].flux).collect();
        let mut left: Vec<(f64, usize, f64, usize)> = vec![];   // (pre-read flux, core, carried-in flux, level) for ZERO-reference cores
        self.ling.clear();
        self.reg_pre.clear();
        for &(_, rc) in &self.reg_pairs { self.reg_pre.insert(rc, self.phi[rc] / self.cores[rc].flux); }
        let mut bad_core = false;
        let mut first: Option<String> = None;
        let tmax = self.by_level.len() - 1;
        let steps = (self.phase / self.dt) as usize;
        let ton = self.phase - 2.0;
        let fall = envf("NS_AFALL", 1.0);
        let bias = envf("NS_ABIAS", 0.0);   // At of DC reset bias held on every core (negative = toward ZERO)
        let mut mmf = vec![0.0f64; self.cores.len()];
        let mut pre = vec![-1.0f64; self.cores.len()];
        let cons_n: Vec<usize> = (0..self.cores.len()).map(|i| self.loops.iter().filter(|l| l.sender == i).count()).collect();
        for s in 0..=tmax {
            // compare with the reference just before the read
            for &c in &self.by_level[s] {
                if c >= nphys {
                    continue;
                }
                let kd = kind_of(ph, c);
                let frac = self.phi[c] / self.cores[c].flux;
                pre[c] = frac;
                let want = (v[c] & 1) == 1;
                if !want && frac > 0.3 { left.push((frac, c, carry[c], s)); }
                let st = &mut self.kinds[kd].1;
                st.n += 1;
                if want {
                    if frac < st.min_one { st.min_one = frac; }
                } else if frac > st.max_zero {
                    st.max_zero = frac;
                }
                if want && frac < 0.85 && std::env::var("NS_AWEAK").is_ok() && kd != 0 && kd != 1 {
                    let pc = &ph.cores[c];
                    eprintln!("WEAK {:.2} lvl {s} core {c} {:?} a={} pre {:.2} (ref {}) b={} pre {:.2} (ref {}) fan a/b loops: {}/{}", frac, pc.k, pc.a, pre[pc.a], v[pc.a]&1, pc.b, pre[pc.b], v[pc.b]&1, cons_n[pc.a], cons_n[pc.b]);
                    for lp in self.loops.iter().filter(|l| l.w.iter().skip(1).any(|&(cc, _)| cc == c)) {
                        let desc: Vec<String> = lp.w.iter().map(|&(cc, n)| {
                            let kk = if cc < nphys { format!("{:?}{}", ph.cores[cc].k, if ph.cores[cc].is_not { "N" } else { "" }) } else { "tap".to_string() };
                            let rf = if cc < nphys { (v[cc] & 1).to_string() } else { "-".to_string() };
                            format!("{cc}:{kk}:{n}:ref{rf}:lvl{}", self.level[cc])
                        }).collect();
                        eprintln!("      loop k={:.2} r={:.2} l={:.0}: {}", lp.k, lp.r, lp.l, desc.join("  "));
                    }
                }
                if (frac > 0.5) != want {
                    st.bad += 1;
                    if !bad_core {
                        first = Some(format!("tick {tick_no} level {s} core {c} ({}) wants {} flux {:.2}", KNAMES[kd], want as u8, frac));
                    }
                    bad_core = true;
                    if std::env::var("NS_ADBG").is_ok() && st.bad <= 6 {
                        let pc = &ph.cores[c];
                        let fa = pre[pc.a];
                        let fb = pre[pc.b];
                        eprintln!("DBG own {:.2} tick {tick_no} lvl {s} core {c} {:?} a={} (lvl {}, ref {}, pre {:.2}) b={} (lvl {}, ref {}, pre {:.2}) want {}",
                            frac, pc.k, pc.a, ph.cores[pc.a].level, v[pc.a] & 1, fa, pc.b, ph.cores[pc.b].level, v[pc.b] & 1, fb, want as u8);
                    }
                }
            }
            if envf("NS_ARESYNC", 1.0) > 0.5 && !self.closed {
                for &c in &self.by_level[s] {
                    if c < nphys && !matches!(ph.cores[c].k, PK::Src | PK::One) {
                        self.phi[c] = if (v[c] & 1) == 1 { self.cores[c].flux } else { 0.0 };
                    }
                }
            }
            if envf("NS_ARESTORE", 0.0) > 0.5 {
                // ideal restoring stage after every inhibit/NOT: level above 0.5 -> full ONE, else ZERO
                for &c in &self.by_level[s] {
                    if c < nphys && ph.cores[c].k == PK::Inh {
                        self.phi[c] = if self.phi[c] / self.cores[c].flux > 0.5 { self.cores[c].flux } else { 0.0 };
                    }
                }
            }
            // active loops: senders at this level plus loops still carrying current
            let mut act: Vec<usize> = self.send_by_level[s].clone();
            for &m in &self.ling {
                if !act.contains(&m) {
                    act.push(m);
                }
            }
            let driven = &self.by_level[s];
            let mut touched: Vec<usize> = driven.clone();
            for &m in &act {
                for &(c, _) in &self.loops[m].w {
                    touched.push(c);
                }
            }
            touched.sort();
            touched.dedup();
            let amp = self.amp[s];
            let dt = self.dt;
            // sine drive (CLOCK.md): strings of at most nmax cores, each with its own choke Ls = 123 mH / cores (spread), current state i_s
            let mut strs: Vec<(Vec<usize>, f64, f64)> = vec![];   // members, Ls (uH), current (A)
            if let Some(sc) = self.sine {
                let n = driven.len();
                if n > 0 {
                    let k = (n as f64 / sc[2]).ceil() as usize;
                    let mut seed = (tick_no as u64 + 1) * 0x9E3779B97F4A7C15 ^ (s as u64 + 7) * 0xD1B54A32D192ED03;
                    for j in 0..k {
                        let mem: Vec<usize> = driven[j * n / k..(j + 1) * n / k].to_vec();
                        seed ^= seed << 13; seed ^= seed >> 7; seed ^= seed << 17;
                        let u = (seed >> 11) as f64 / (1u64 << 53) as f64 * 2.0 - 1.0;
                        let ls = (3500.0 - 35.7 * (mem.len() as f64 - 14.0)).clamp(1500.0, 3500.0) * (1.0 + sc[6] * u);   // sinedrv scan: peak 0.25 A, flipped by 18-19.5 us
                        strs.push((mem, ls, 0.0));
                    }
                }
            }
            let mut str_pk: Vec<f64> = vec![0.0; strs.len()];
            for st in 0..steps {
                let t = (st as f64 + 0.5) * dt;
                let pulse = (t / self.rise).min(1.0).min(((ton - t) / fall).max(0.0));
                for &c in &touched {
                    mmf[c] = -bias;
                }
                if let Some(sc) = self.sine {
                    for (mem, _, is) in strs.iter() {
                        for &c in mem { mmf[c] -= sc[1] * is; }
                    }
                } else {
                    for &c in driven {
                        mmf[c] -= amp * pulse;
                    }
                }
                for &m in &act {
                    let lp = &self.loops[m];
                    for &(c, n) in &lp.w {
                        mmf[c] += n * lp.pi;
                    }
                }
                for _sweep in 0..40 {
                    let mut change: f64 = 0.0;
                    for &m in &act {
                        let (old_i, old_v) = (self.loops[m].pi, self.loops[m].pv);
                        let iter_i = self.loops[m].i;
                        for &(c, n) in &self.loops[m].w {
                            mmf[c] -= n * iter_i;
                        }
                        let lp = &self.loops[m];
                        let (cap, k, r, l) = (lp.cap, lp.k, lp.r, lp.l);
                        let resid = |x: f64| {
                            let vd = Self::diode_v(x, k);
                            let cur = x + cap * (vd - old_v) / dt;
                            let mut e = -vd - r * cur - l * (cur - old_i) / dt;
                            for &(c, n) in &lp.w {
                                let core = &self.cores[c];
                                let f = mmf[c] + n * cur;
                                let new = core.switched(self.phi[c], f, dt) + core.reversible(f);
                                e -= n * (new - self.phi[c] - self.psi[c]) / dt;
                            }
                            (e, cur, vd)
                        };
                        let (mut lo, mut hi) = (-1.0, 2.0);
                        for _ in 0..26 {
                            let x = 0.5 * (lo + hi);
                            if resid(x).0 > 0.0 { lo = x; } else { hi = x; }
                        }
                        let (_, cur, vd) = resid(lo);
                        change = change.max((cur - old_i).abs());
                        let lp = &mut self.loops[m];
                        lp.i = cur;
                        lp.v = vd;
                        for &(c, n) in &self.loops[m].w {
                            mmf[c] += n * cur;
                        }
                    }
                    if change < 2e-4 { break; }
                }
                if let Ok(tr) = std::env::var("NS_ATRACE") {
                    let ids: Vec<usize> = tr.split(',').filter_map(|x| x.trim().parse().ok()).collect();
                    if st % ((steps / 6).max(1)) == 0 || st + 1 == steps {
                        let mut line = String::new();
                        for &c in &ids {
                            if touched.binary_search(&c).is_ok() {
                                line += &format!(" c{c}: phi {:.2} mmf {:+.3}", self.phi[c] / self.cores[c].flux, mmf[c]);
                            }
                        }
                        if !line.is_empty() {
                            let li: Vec<String> = act.iter().filter(|&&m| self.loops[m].w.iter().any(|&(c, _)| ids.contains(&c))).map(|&m| format!("L{m}:{:+.3}A", self.loops[m].i)).collect();
                            eprintln!("TR lvl {s} t {:.1}us{} | {}", t, line, li.join(" "));
                        }
                    }
                }
                let old_tot: Vec<f64> = if self.sine.is_some() { driven.iter().map(|&c| self.phi[c] + self.psi[c]).collect() } else { vec![] };
                for &c in &touched {
                    let core = self.cores[c];
                    self.phi[c] = core.switched(self.phi[c], mmf[c], dt);
                    self.psi[c] = core.reversible(mmf[c]);
                }
                if let Some(sc) = self.sine {
                    // string circuit: Vs sin -> choke -> rectifier -> N cores (emf = -N0 d(flux)/dt, cores at the clock level only)
                    let vs = sc[0] * (2.0 * std::f64::consts::PI * t / (2.0 * self.phase)).sin();
                    let pos: std::collections::HashMap<usize, usize> = driven.iter().enumerate().map(|(i, &c)| (c, i)).collect();
                    for (k, (mem, ls, is)) in strs.iter_mut().enumerate() {
                        let emf: f64 = mem.iter().map(|&c| { let i = pos[&c]; -sc[1] * ((self.phi[c] + self.psi[c]) - old_tot[i]) / dt }).sum();
                        let r = sc[3] * mem.len() as f64 + sc[5];
                        let vd = vs - sc[4] - emf - *is * r;
                        if *is > 0.0 || vd > 0.0 { *is = (*is + vd / (*ls + 5.0) * dt).max(0.0); }
                        if *is > str_pk[k] { str_pk[k] = *is; }
                    }
                }
                for &m in &act {
                    self.loops[m].pi = self.loops[m].i;
                    self.loops[m].pv = self.loops[m].v;
                    let a = self.loops[m].i.abs();
                    if a > self.loops[m].peak { self.loops[m].peak = a; }
                    if a > self.peak_i { self.peak_i = a; }
                }
            }
            if self.sine.is_some() { for &p in &str_pk { self.sine_stat.0 = self.sine_stat.0.min(p); self.sine_stat.1 = self.sine_stat.1.max(p); self.sine_stat.2 += 1; } }
            // loops that still carry current continue into the next step
            let mut next: Vec<usize> = vec![];
            for &m in &act {
                if self.loops[m].i.abs() > 1e-5 {
                    next.push(m);
                } else {
                    self.loops[m].i = 0.0;
                    self.loops[m].v = 0.0;
                    self.loops[m].pi = 0.0;
                    self.loops[m].pv = 0.0;
                }
            }
            self.ling = next;
        }
        // outputs: capture into register copies, taps
        let mut bad_out = false;
        self.out.clear();
        for &(cc, rc) in &self.reg_pairs.clone() {
            let frac = self.phi[rc] / self.cores[rc].flux;
            let want = (v[cc] & 1) == 1;
            if std::env::var("NS_AREGDBG").is_ok() {
                eprintln!("REG cap {cc} (lvl {}, kind {:?}) -> copy {rc} (lvl {}, kind {:?}, loops from it {}) pre-capture {:.2} final {:.2} want {}", self.level[cc], ph.cores[cc].k, if rc < nphys { self.level[rc] } else { 99 }, if rc < nphys { format!("{:?}", ph.cores[rc].k) } else { "ext".into() }, self.loops.iter().filter(|l| l.sender == rc).count(), self.reg_pre.get(&rc).copied().unwrap_or(-1.0), frac, want as u8);
            }
            if std::env::var("NS_AREGDBG").is_ok() && (frac > 0.5) != want {
                for (m, lp) in self.loops.iter().enumerate().filter(|(_, l)| l.w.iter().skip(1).any(|&(c, _)| c == rc)) {
                    eprintln!("   LOOP {m} sender {} lvl {} k {:.2} r {:.2} l {:.0} peak {:.3} A  w {:?}", lp.sender, lp.level, lp.k, lp.r, lp.l, lp.peak, lp.w);
                }
            }
            self.out.push((cc, frac > 0.5));
            let st = &mut self.kinds[0].1;
            if want { if frac < st.min_one { st.min_one = frac; } } else if frac > st.max_zero { st.max_zero = frac; }
            if (frac > 0.5) != want {
                bad_out = true;
                if first.is_none() { first = Some(format!("tick {tick_no} register copy {rc} wants {} got {:.2}", want as u8, frac)); }
            }
        }
        if std::env::var("NS_ALEFT").is_ok() {
            left.sort_by(|a, b| b.0.partial_cmp(&a.0).unwrap());
            eprintln!("LEFT tick {tick_no}: {} ZERO-reference cores read above 0.3 (pre-read flux; carried-in = flux at the start of the tick = what the previous tick left)", left.len());
            for &(f, c, ca, lv) in left.iter().take(40) {
                let nl = self.loops.iter().filter(|l| l.sender == c).count();
                let nr: Vec<usize> = self.loops.iter().filter(|l| l.sender == c).map(|l| l.w.len() - 1).collect();
                eprintln!("LEFT  core {c} {:?} lvl {lv} pre {f:.2} carried-in {ca:.2} added-this-tick {:.2} loops {nl} recv {:?}", ph.cores[c].k, f - ca, nr);
            }
        }
        let _ = &self.taps;
        self.ticks += 1;
        if bad_core { self.ticks_bad_core += 1; }
        if bad_out { self.ticks_bad_out += 1; }
        if let Some(f) = first { if self.first_bad.len() < 8 { self.first_bad.push((tick_no, f)); } }
    }

    pub fn report(&self) {
        println!("analog layer 2: {} cores, {} loops, {} ticks run", self.ph_n, self.n_loops, self.ticks);
        println!("  ticks with any wrong core before its read: {} ; ticks with a wrong register capture: {}", self.ticks_bad_core, self.ticks_bad_out);
        if self.closed { println!("  closed loop: analog register state replaced the digital one; {} register bits differed from the reference in {} ticks", self.diverged, self.ticks_bad_out); }
        println!("  peak loop current {:.3} A", self.peak_i);
        if self.sine.is_some() { println!("  sine clock: {} string drives; peak string current min {:.3} A, max {:.3} A (nominal 0.176 A at 29 turns)", self.sine_stat.2, self.sine_stat.0, self.sine_stat.1); }
        println!("  kind              reads   wrong  weakest ONE  strongest ZERO");
        for (n, s) in &self.kinds {
            if s.n > 0 {
                println!("  {:<16} {:>8} {:>7}   {:>8.2}   {:>8.2}", n, s.n, s.bad, if s.min_one > 8.0 { f64::NAN } else { s.min_one }, s.max_zero);
            }
        }
        for (t, m) in &self.first_bad {
            println!("  first problems: {m} (tick {t})");
        }
    }
}

/// Minimal single-gate test: sources A, B (level 0), inhibit A and not B (level 1), delay (level 2).
/// `inhtest` prints the inhibit core's flux fraction before its read for the four input pairs. Uses the same env as the CPU run.
pub fn inhtest(mode: Mode) {
    use crate::phys::{PCore, Phys, Stats};
    let nsrc = 2;
    for &(a, b) in &[(1u64, 0u64), (1, 1), (0, 1), (0, 0)] {
        let two = envf("NS_ATWO", 0.0) > 0.5;
        let mut cores = vec![
            PCore { k: PK::Src, a: 0, b: 0, level: 0, is_not: false },
            PCore { k: PK::Src, a: 0, b: 0, level: 0, is_not: false },
            PCore { k: PK::Inh, a: 0, b: 1, level: 1, is_not: false },
            PCore { k: PK::Dly, a: 2, b: 2, level: 2, is_not: false },
        ];
        if two {
            cores.push(PCore { k: PK::Inh, a: 0, b: 1, level: 1, is_not: false });
            cores.push(PCore { k: PK::Dly, a: 4, b: 4, level: 2, is_not: false });
        }
        let ph = Phys {
            cores, t: 2, nsrc, capture: vec![], copies: vec![], taps: vec![], node: vec![], cid: vec![], ext_users: vec![0; if two { 6 } else { 4 }],
            cap_levels: vec![], fanout: vec![], stats: Stats::default(), stuck: vec![],
        };
        let mut an = Analog::new(&ph, 2, mode);
        let o = a & !b & 1;
        let v = if two { vec![a, b, o, o, o, o] } else { vec![a, b, o, o] };
        an.tick(&ph, &v, 0);
        let st = &an.kinds[3].1;
        let dl = &an.kinds[5].1;
        println!("a={a} b={b}: inhibit flux before read  ONE-case {:.3}  ZERO-case {:.3};  delay after: ONE {:.3} ZERO {:.3}",
            if st.min_one > 8.0 { f64::NAN } else { st.min_one }, st.max_zero,
            if dl.min_one > 8.0 { f64::NAN } else { dl.min_one }, dl.max_zero);
    }
}
