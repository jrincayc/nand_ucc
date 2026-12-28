//! Rung 2 (half adder) as built: 11 cores, switch-written input cores with write loops, clock strings, probe taps.
//! `sdloop rung2`.  Env: R2_N0 (clock mmf in turns at 0.1125 A/turn, default 26), R2_N1 12, R2_N2 2, R2_NI 3, R2_L 100,
//! R2_KD 4.8 (logic loop diode drop, x germanium model), R2_KR 1.6 (loop R scale), R2_KPHI 14.4, R2_NW 10, R2_RW 27, R2_VW 9,
//! R2_KDW 1.6 (write loop diode), R2_TRIALS 40, R2_W (spread multiple, 1.0 = book), R2_NODW=1 (remove write-loop diode).
use super::chain::Corner;
use super::cuox::Diode;
use super::net::{Core, Net};
use super::{mid, BOOK};

const DT: f64 = 0.05;

fn envf(k: &str, d: f64) -> f64 { std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d) }

struct Rng(u64);
impl Rng {
    fn u(&mut self) -> f64 {
        self.0 ^= self.0 >> 12; self.0 ^= self.0 << 25; self.0 ^= self.0 >> 27;
        (self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11) as f64 / (1u64 << 52) as f64 - 1.0
    }
}

// cores
const IA: usize = 0; const IA2: usize = 1; const IB: usize = 2; const IB2: usize = 3; const ONE: usize = 4;
const G1: usize = 5; const G2: usize = 6; const DA: usize = 7; const NB: usize = 8; const S: usize = 9; const C: usize = 10;
const NAMES: [&str; 11] = ["IA", "IA2", "IB", "IB2", "ONE", "G1", "G2", "DA", "NB", "S", "C"];
const DEPTH: [usize; 11] = [0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2];

#[derive(Clone, Copy, PartialEq)]
enum Mode { Slow, Fast, Random(u64) }

/// Returns (S flux fraction, C flux fraction, probe peak volts for S and C when read, worst idle-state input-core read flux) for a word a,b.
fn run_word(mode: Mode, a: bool, b: bool, w: f64) -> ([f64; 2], [f64; 2], f64) {
    let (n0eq, n1, n2, ni) = (envf("R2_N0", 26.0), envf("R2_N1", 12.0), envf("R2_N2", 2.0), envf("R2_NI", 3.0));
    let (l, kd, kr, kphi) = (envf("R2_L", 100.0), envf("R2_KD", 4.8), envf("R2_KR", 1.6), envf("R2_KPHI", 14.4));
    let (nw, rw, vw, kdw) = (envf("R2_NW", 10.0), envf("R2_RW", 27.0), envf("R2_VW", 9.0), envf("R2_KDW", 1.6));
    let nodw = std::env::var("R2_NODW").is_ok();
    let rp = envf("R2_RP", 4.7);
    let mut rng = Rng(match mode { Mode::Random(s) => s.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1, _ => 1 });
    // pick: +1 high side for slow corner; random in [-1,1] for random builds
    let mut pick = |slow: f64| match mode { Mode::Slow => slow, Mode::Fast => -slow, Mode::Random(_) => rng.u() * w };
    let mut cores = vec![];
    for _ in 0..11 {
        let flux = mid(0) * kphi * (1.0 + BOOK[0] * match mode { Mode::Random(_) => pick(0.0), _ => 0.0 });
        let threshold = match mode {
            Mode::Slow => mid(1) * (1.0 + BOOK[1]),
            Mode::Fast => 0.15 * mid(1) / 0.21,
            Mode::Random(_) => (0.185 + 0.035 * pick(0.0)) * mid(1) / 0.21,
        };
        let gs = mid(2) * (1.0 + BOOK[2] * pick(1.0));
        cores.push(Core { flux, threshold, gs, squareness: 0.9 });
    }
    // loops: (windings), diode kind
    let mut loops: Vec<Vec<(usize, f64)>> = vec![];
    let mut is_write = vec![];
    let src = |loops: &mut Vec<Vec<(usize, f64)>>, wr: &mut Vec<bool>, s: usize, r: &[(usize, f64)]| {
        let mut v = vec![(s, n1)]; v.extend_from_slice(r); loops.push(v); wr.push(false);
    };
    src(&mut loops, &mut is_write, IA, &[(G1, n2), (DA, n2)]);
    src(&mut loops, &mut is_write, IA2, &[(G2, -ni)]);
    src(&mut loops, &mut is_write, IB, &[(G1, -ni), (G2, n2)]);
    src(&mut loops, &mut is_write, IB2, &[(NB, -ni)]);
    src(&mut loops, &mut is_write, ONE, &[(NB, n2)]);
    src(&mut loops, &mut is_write, G1, &[(S, n2)]);
    src(&mut loops, &mut is_write, G2, &[(S, n2)]);
    src(&mut loops, &mut is_write, DA, &[(C, n2)]);
    src(&mut loops, &mut is_write, NB, &[(C, -ni)]);
    let nlogic = loops.len();
    let tt = if std::env::var("R2_NOTAP").is_ok() { 0.0 } else { n1 };
    loops.push(vec![(S, tt)]); is_write.push(false);   // tap S
    loops.push(vec![(C, tt)]); is_write.push(false);   // tap C
    let ntap = 2;
    for c in [IA, IA2, IB, IB2, ONE] { loops.push(vec![(c, if std::env::var("R2_NOWR").is_ok() { 0.0 } else { nw })]); is_write.push(true); }
    let m = loops.len();
    let mut net = Net::new(cores, loops, Diode::Germanium, 1.0, mid(5), 0.0);
    for j in 0..m {
        let spread = |net_w: f64| net_w;
        let _ = spread;
        if is_write[j] {
            net.diode[j] = Diode::Short;
            net.k[j] = kdw;
            let _ = nodw;
            net.r[j] = rw + 0.3;
            net.l[j] = 5.0;
        } else {
            net.k[j] = kd * (1.0 + BOOK[4] * pick(1.0));
            net.r[j] = if j >= nlogic { mid(5) * kr + rp } else { mid(5) * kr * (1.0 + BOOK[5] * pick(1.0)) };
            net.l[j] = if j >= nlogic { 5.0 } else { l * (1.0 + 0.15 * pick(0.0)) };
        }
    }
    let amp = n0eq * mid(3) * (1.0 + BOOK[3] * pick(-1.0));
    let rise = if mode == Mode::Fast { 1.0 } else { 2.0 };
    let phase_len = 14.0;
    let mut probe = [0.0f64; 2];
    let mut res = ([0.0; 2], [0.0; 2], 0.0);
    let mut drive = vec![0.0; 11];
    for phase in 0..4usize {
        // phase 0 (odd-type): write word. phase 1 (even): clock A. phase 2 (odd): clock B, write next word (unused). outputs measured after phase 2.
        let clock_parity = if phase % 2 == 0 { 1 } else { 0 };    // depth parity read in this phase
        let direct = std::env::var("R2_DIRECT").is_ok();
        let writing = phase == 0 && !direct;
        if phase == 0 && direct { for c in [IA, IA2, IB, IB2, ONE] { let closed = match c { IA | IA2 => a, IB | IB2 => b, _ => true }; net.phi[c] = if closed { net.cores[c].flux } else { 0.0 }; } }
        for step in 0..(phase_len / DT) as usize {
            let t = (step as f64 + 0.5) * DT;
            let pulse = (t / rise).min(1.0).min((phase_len - 2.0 - t).max(0.0));
            for k in 0..11 { drive[k] = if DEPTH[k] % 2 == clock_parity && phase < 3 { amp * pulse } else { 0.0 }; }
            // write loops
            for (idx, &c) in [IA, IA2, IB, IB2, ONE].iter().enumerate() {
                let closed = match c { IA | IA2 => a, IB | IB2 => b, _ => true };
                net.emf[nlogic + ntap + idx] = if writing && closed { vw * pulse } else { 0.0 };
                // the gated write path is an open circuit unless the MOSFET is on (a diode cannot block it: read-induced current has the same sense as the write current)
                net.r[nlogic + ntap + idx] = if (writing && closed) || std::env::var("R2_ALWAYSON").is_ok() { rw + 0.3 } else { 1.0e6 };
            }
            net.step(&drive, DT);
            if phase == 3 { }
        }
        if std::env::var("R2_DEBUG").is_ok() { println!("{}", format!("    end of phase {phase}: ") + &(0..11).map(|k| format!("{}={:.2}", NAMES[k], net.phi[k] / net.cores[k].flux)).collect::<Vec<_>>().join(" ")); }
        if phase == 2 { res.0 = [net.phi[S] / net.cores[S].flux, net.phi[C] / net.cores[C].flux]; }
    }
    // phase 3: clock A reads S and C: probe current through the taps
    for step in 0..(phase_len / DT) as usize {
        let t = (step as f64 + 0.5) * DT;
        let pulse = (t / rise).min(1.0).min((phase_len - 2.0 - t).max(0.0));
        for k in 0..11 { drive[k] = if DEPTH[k] % 2 == 0 { amp * pulse } else { 0.0 }; }
        for j in 0..ntap { net.emf[nlogic + ntap - ntap + j] = 0.0; }
        for idx in 0..5 { net.emf[nlogic + ntap + idx] = 0.0; }
        net.step(&drive, DT);
        for j in 0..ntap { probe[j] = probe[j].max(net.i[nlogic + j] * rp); }
    }
    res.1 = probe;
    res
}

pub fn run() {
    let trials = envf("R2_TRIALS", 40.0) as u64;
    let w = envf("R2_W", 1.0);
    let words = [(false, false), (false, true), (true, false), (true, true)];
    println!("rung 2: N0eq {} N1 {} N2 {} Ni {} L {} KD {} KR {} Nw {} Rw {} Vw {}", envf("R2_N0", 26.0), envf("R2_N1", 12.0), envf("R2_N2", 2.0), envf("R2_NI", 3.0), envf("R2_L", 100.0), envf("R2_KD", 4.8), envf("R2_KR", 1.6), envf("R2_NW", 10.0), envf("R2_RW", 27.0), envf("R2_VW", 9.0));
    let mut report = |label: &str, mode: Mode, quiet: bool| -> (f64, f64, bool) {
        let (mut one, mut zero, mut ok) = (1.0f64, 0.0f64, true);
        let (mut pone, mut pzero) = (1e9f64, 0.0f64);
        for &(a, b) in &words {
            let (f, p, _) = run_word(mode, a, b, w);
            let (s, c) = (a ^ b, a & b);
            for (idx, want) in [s, c].into_iter().enumerate() {
                if want { one = one.min(f[idx]); pone = pone.min(p[idx]); } else { zero = zero.max(f[idx]); pzero = pzero.max(p[idx]); }
            }
            if !quiet { println!("  {label} A={} B={}: S flux {:.2} (want {}), C flux {:.2} (want {}), probe peak S {:.2} V, C {:.2} V", a as u8, b as u8, f[0], s as u8, f[1], c as u8, p[0], p[1]); }
        }
        ok &= one - zero > 0.5;
        (one, zero, ok)
    };
    for (nm, m) in [("slow corner", Mode::Slow), ("fast corner", Mode::Fast)] { let r = report(nm, m, false); println!("  {nm}: smallest ONE {:.2}, largest ZERO {:.2}", r.0, r.1); }
    let mut good = 0; let (mut mo, mut mz) = (1.0f64, 0.0f64);
    for s in 0..trials { let r = report("", Mode::Random(s + 1), true); if r.2 { good += 1; } mo = mo.min(r.0); mz = mz.max(r.1); }
    println!("random builds at {w}x book spreads: {good} of {trials} correct on all four inputs (worst ONE {mo:.2}, worst ZERO {mz:.2})");
}
